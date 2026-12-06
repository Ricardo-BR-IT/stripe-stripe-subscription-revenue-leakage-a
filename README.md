# Stripe Subscription Revenue Leakage Auditor (STRIPE)

Automates the identification of revenue leakage caused by misaligned proration logic and subscription billing cycles by reconciling Stripe Subscription schedules against actual invoice line items. It detects discrepancies between expected recurring revenue and actual billed amounts due to mid-cycle plan changes or trial-to-paid transition errors.

- **Live Cloud Console & OAuth Install:** https://www.cronorio.com.br/platform-hub/apps/stripe/stripe-stripe-subscription-revenue-leakage-a
- **REST Execution Endpoint:** `https://www.cronorio.com.br/platform-hub/api/stripe/stripe-stripe-subscription-revenue-leakage-a/execute`
- **Webhook Receiver:** `https://www.cronorio.com.br/platform-hub/webhooks/stripe/stripe-stripe-subscription-revenue-leakage-a`
- **Commercial License (Stripe / PIX):** https://www.cronorio.com.br/venture-studio/apps/stripe-stripe-subscription-revenue-leakage-a/checkout.php?plan=Pro&amount=79

## Run Tests Locally
```bash
pytest test_handler.py -v
```
