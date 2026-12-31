def calculate_sale_total(unit_price, quantity):
    if unit_price < 0 or quantity <= 0:
        raise ValueError("Prix ou quantité invalide")
    return round(unit_price * quantity, 2)

def validate_stock_entry(quantity):
    if quantity <= 0:
        raise ValueError("La quantité doit être positive")
    return True
