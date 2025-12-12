# Payment links configuration
# Map display amounts to payment URLs
# Edit this file to update payment links

PAYMENT_LINKS = {
    20: "https://buy.stripe.com/eVq4gy85P4wdenkc1H9Fa1d",
    30: "https://buy.stripe.com/3cI7sK3PzaUB5QOfdT9Fa1e",
    50: "https://buy.stripe.com/4gM6oGeud4wda74c1H9Fa1b",
    60: "https://buy.stripe.com/14A3cu2Lv3s94MKaXD9Fa1g",
    80: "https://buy.stripe.com/14A9AS71L9Qxgvsd5L9Fa1h",
    100: "https://buy.stripe.com/00wbJ0adXaUB930d5L9Fa1c",
    150: "https://buy.stripe.com/eVq6oGcm56EldjgghX9Fa1a",
    200: "https://buy.stripe.com/00waEWbi1e6Ncfc8Pv9Fa1i", 
    300: "https://buy.stripe.com/fZu6oG4TDd2J4MKe9P9Fa1j",  
    400: "https://buy.stripe.com/3cI4gybi15Ahfroc1H9Fa1k", 
    500: "https://buy.stripe.com/aFafZg2Lve6N3IGfdT9Fa1l",  
}


def get_payment_link(amount: float) -> str:
    """Get payment link for a given amount."""
    # Try exact match first
    if amount in PAYMENT_LINKS:
        return PAYMENT_LINKS[amount]
    
    # Try integer conversion
    int_amount = int(amount)
    if int_amount in PAYMENT_LINKS:
        return PAYMENT_LINKS[int_amount]
    
    return None
