from telegram.ext import Updater, CommandHandler
import stripe
import requests
import os

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
STRIPE_API_KEY = os.getenv("STRIPE_API_KEY")

stripe.api_key = STRIPE_API_KEY

def get_bin_info(bin_code):
    try:
        response = requests.get(f'https://lookup.binlist.net/{bin_code}')
        data = response.json()
        return f"""
BIN: {bin_code}
Brand: {data.get('scheme', 'N/A').upper()}
Bank: {data['bank']['name']}
Country: {data['country']['name']} {data['country']['emoji']}
        """.strip()
    except:
        return "BIN info not found."

def check_cc(update, context):
    try:
        cc_input = ' '.join(context.args).strip()
        cc_number, exp_month, exp_year, cvv = cc_input.split('|')

        token = stripe.Token.create(
            card={
                "number": cc_number,
                "exp_month": int(exp_month),
                "exp_year": int(exp_year),
                "cvc": cvv,
            },
        )

        charge = stripe.Charge.create(
            amount=50,
            currency='usd',
            source=token.id,
            description="Test charge from CC checker bot"
        )

        result = "✅ Approved - CHARGED $0.50"
    except stripe.error.CardError as e:
        result = f"❌ Declined - {e.user_message}"
    except Exception as e:
        result = f"❌ Error - {str(e)}"

    bin_code = cc_number[:6]
    bin_info = get_bin_info(bin_code)

    update.message.reply_text(f"{result}\n\n{bin_info}")

def start(update, context):
    update.message.reply_text("👋 Welcome to CC Checker Bot.\nUse command like:\n`/check 4242424242424242|12|2026|123`", parse_mode='Markdown')

def main():
    updater = Updater(TELEGRAM_BOT_TOKEN, use_context=True)
    dp = updater.dispatcher

    dp.add_handler(CommandHandler("start", start))
    dp.add_handler(CommandHandler("check", check_cc))

    updater.start_polling()
    updater.idle()

if __name__ == '__main__':
    main()
