"""Worked renewal example. No observational rows or customer inputs."""
import csv
def scenarios(web):
    dest=web/'renewal-example.csv'
    with dest.open('w',newline='',encoding='utf-8')as f:
        writer=csv.writer(f)
        writer.writerow('vacant_months renewal_aed alternative_rent_aed move_cost_aed reletting_annual_rent_aed tenant_alternative_total_aed owner_alternative_income_aed tenant_gain_aed owner_gain_aed combined_gain_aed'.split())
        for vacancy in (0,1,2):
            other=88000
            cost=5000
            relet=96000
            cost_of_moving=other+cost
            income=(12-vacancy)*relet//12
            for price in range(80000,96001,500):
                writer.writerow([vacancy,price,other,cost,relet,cost_of_moving,income,cost_of_moving-price,price-income,cost_of_moving-income])
    return dest
