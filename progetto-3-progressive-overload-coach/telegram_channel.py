import hmac
import os

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.exceptions import TelegramAPIError
from sanic import response

from rasa.core.channels.telegram import TelegramInput, TelegramOutput


# ============================================================
# CONTROLLO DEGLI UTENTI AUTORIZZATI
# ============================================================

def is_authorized_update(update, allowed_users):
    """Accetta messaggi testuali e pulsanti di utenti autorizzati."""

    if not isinstance(update, dict) or "edited_message" in update:
        return False

    # Gestione dei pulsanti interattivi.
    if "callback_query" in update:
        if "message" in update:
            return False

        callback = update["callback_query"]
        if not isinstance(callback, dict):
            return False

        sender = callback.get("from")
        message = callback.get("message")

        if not isinstance(callback.get("data"), str):
            return False
        if not isinstance(callback.get("id"), str):
            return False
        if not isinstance(message, dict):
            return False
        if type(message.get("message_id")) is not int:
            return False

    # Gestione dei normali messaggi testuali.
    else:
        message = update.get("message")
        if not isinstance(message, dict):
            return False

        sender = message.get("from")
        if not isinstance(message.get("text"), str):
            return False

    if not isinstance(sender, dict):
        return False

    chat = message.get("chat")
    if not isinstance(chat, dict):
        return False

    user_id = sender.get("id")
    chat_id = chat.get("id")

    # Accetta soltanto chat private degli utenti autorizzati.
    return (
        type(user_id) is int
        and type(chat_id) is int
        and user_id in allowed_users
        and chat.get("type") == "private"
        and chat_id == user_id
    )


# ============================================================
# PERSONALIZZAZIONE DELL'INTERFACCIA TELEGRAM
# ============================================================

class CustomTelegramOutput(TelegramOutput):
    """Organizza i pulsanti e memorizza le conferme correnti."""

    MENU_LABELS = {
        "/log_workout": "📝 Registra",
        "/get_history": "📋 Storico",
        "/get_last_workout": "🕒 Ultima sessione",
        "/get_progress": "📈 Progressi",
        "/get_personal_record": "🏆 Record",
        "/suggest_weight": "💪 Carico",
        "/set_goal": "🎯 Nuovo obiettivo",
        "/get_goal": "📌 I miei obiettivi"
    }

    def __init__(self, access_token, confirmation_messages):
        super().__init__(access_token)
        # Il dizionario e' condiviso con il canale di input.
        self.confirmation_messages = confirmation_messages

    async def send_text_with_buttons(
        self,
        recipient_id,
        text,
        buttons,
        button_type="inline",
        **kwargs
    ):
        # Mantiene il comportamento originale per le tastiere
        # che non utilizzano pulsanti inline.
        if button_type not in ("inline", "vertical"):
            await super().send_text_with_buttons(
                recipient_id, text, buttons,
                button_type=button_type, **kwargs
            )
            return

        keyboard = InlineKeyboardMarkup()
        telegram_buttons = []

        for button in buttons:
            payload = button["payload"]
            title = self.MENU_LABELS.get(payload, button["title"])
            telegram_buttons.append(
                InlineKeyboardButton(text=title, callback_data=payload)
            )

        # Una colonna per gli esercizi, due per il menu e le conferme.
        exercise_selection = any(
            button["payload"].startswith("/inform") and '"exercise":' in button["payload"]
            for button in buttons
        )
        columns = 1 if exercise_selection or button_type == "vertical" else 2

        for index in range(0, len(telegram_buttons), columns):
            keyboard.row(*telegram_buttons[index:index + columns])

        # Riconosce i messaggi di conferma degli allenamenti e obiettivi.
        is_confirmation = any(
            button["payload"] in ("/affirm", "/deny")
            for button in buttons
        )
        chat_id = int(recipient_id)

        # Una nuova conferma sostituisce quella precedente.
        if is_confirmation:
            self.confirmation_messages.pop(chat_id, None)

        message = await self.send_message(
            recipient_id, text, reply_markup=keyboard
        )

        # Memorizza l'identificativo del messaggio realmente inviato.
        if is_confirmation:
            self.confirmation_messages[chat_id] = message.message_id


# ============================================================
# CONNETTORE TELEGRAM PROTETTO
# ============================================================

class SecureTelegramInput(TelegramInput):
    """Protegge il webhook, gli accessi e i pulsanti di conferma."""

    @classmethod
    def from_credentials(cls, credentials):
        # Le informazioni riservate rimangono nell'ambiente locale.
        token = os.environ["TELEGRAM_BOT_TOKEN"]
        secret = os.environ["TELEGRAM_WEBHOOK_SECRET"]
        allowed_users = {
            int(user_id.strip())
            for user_id in os.environ["TELEGRAM_ALLOWED_USER_IDS"].split(",")
        }

        if not token or not secret or not allowed_users:
            raise ValueError("Configurazione Telegram incompleta.")

        if any(user_id <= 0 for user_id in allowed_users):
            raise ValueError("Identificativi Telegram non validi.")

        channel = cls(
            access_token=token,
            verify=credentials["verify"],
            webhook_url=None
        )
        channel.webhook_secret = secret
        channel.allowed_users = allowed_users

        # Una sola conferma corrente per chat, condivisa con l'output.
        # Il riavvio del server invalida tutte le conferme precedenti.
        channel.confirmation_messages = {}

        return channel

    def get_output_channel(self):
        # Evita la registrazione automatica del webhook: il webhook
        # viene configurato manualmente con il codice segreto.
        output = CustomTelegramOutput(
            self.access_token, self.confirmation_messages
        )
        self.telegram_output = output
        return output

    def blueprint(self, on_new_message):
        # Riutilizza la gestione dei messaggi del connettore Rasa.
        telegram_blueprint = super().blueprint(on_new_message)

        @telegram_blueprint.middleware("request")
        async def verify_request(request):
            # Blocca tutte le rotte Telegram tranne il webhook POST.
            if (
                request.method != "POST"
                or request.path != "/webhooks/telegram/webhook"
            ):
                return response.text("Not found", status=404)

            # Autentica la richiesta prima di leggere i dati dell'utente.
            received_secret = request.headers.get(
                "X-Telegram-Bot-Api-Secret-Token", ""
            )
            if not hmac.compare_digest(
                received_secret.encode("utf-8"),
                self.webhook_secret.encode("utf-8")
            ):
                return response.text("Forbidden", status=403)

            update = request.json
            if not is_authorized_update(update, self.allowed_users):
                return response.text("Ignored", status=200)

            callback = update.get("callback_query")

            if callback is not None:
                chat_id = callback["message"]["chat"]["id"]
                message_id = callback["message"]["message_id"]
                payload = callback["data"]

                # Una conferma deve appartenere al messaggio corrente.
                if payload in ("/affirm", "/deny"):
                    expected_id = self.confirmation_messages.get(chat_id)

                    if expected_id is None or message_id != expected_id:
                        # Non modifica la conferma corrente se il clic
                        # riguarda un vecchio messaggio.
                        try:
                            await self.telegram_output.answer_callback_query(
                                callback["id"],
                                text="Questa conferma non è più valida.",
                                show_alert=True
                            )
                        except TelegramAPIError:
                            pass

                        return response.text("Expired confirmation", status=200)

                # Consuma la conferma prima di inoltrare il clic a Rasa.
                self.confirmation_messages.pop(chat_id, None)

                # Chiude l'indicatore di caricamento del pulsante.
                try:
                    await self.telegram_output.answer_callback_query(
                        callback["id"]
                    )
                except TelegramAPIError:
                    pass

            else:
                # Un nuovo messaggio testuale invalida i vecchi pulsanti.
                # L'utente puo' comunque confermare o annullare via testo.
                chat_id = update["message"]["chat"]["id"]
                self.confirmation_messages.pop(chat_id, None)

            # Solo le richieste autorizzate proseguono verso Rasa.
            return None

        return telegram_blueprint
