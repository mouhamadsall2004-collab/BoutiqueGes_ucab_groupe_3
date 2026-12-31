import pytest
from src.business import calculate_sale_total, validate_stock_entry

def test_total_vente():
    assert calculate_sale_total(2500, 3) == 7500

def test_refus_quantite_stock_invalide():
    with pytest.raises(ValueError):
        validate_stock_entry(0)
