"""
Validare Cod Numeric Personal.
"""


def validate_cnp(cnp: str) -> tuple[bool, str]:
    """
    Validează un CNP românesc.
    Returnează (is_valid, error_message).
    """
    if not cnp or not cnp.isdigit():
        return False, "CNP-ul trebuie să conțină doar cifre."

    if len(cnp) != 13:
        return False, "CNP-ul trebuie să aibă exact 13 cifre."

    s = int(cnp[0])
    if s not in (1, 2, 3, 4, 5, 6, 7, 8):
        return False, "Prima cifră a CNP-ului este invalidă."

    mm = int(cnp[3:5])
    dd = int(cnp[5:7])
    if mm < 1 or mm > 12:
        return False, "Luna din CNP este invalidă."
    if dd < 1 or dd > 31:
        return False, "Ziua din CNP este invalidă."

    return True, ""
