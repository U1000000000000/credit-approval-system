from math import pow

def calculate_emi(principal, annual_rate, tenure_months):
    r = annual_rate / (12 * 100)
    n = tenure_months
    if r == 0:
        return principal / n
    emi = principal * r * pow(1 + r, n) / (pow(1 + r, n) - 1)
    return round(emi, 2)
