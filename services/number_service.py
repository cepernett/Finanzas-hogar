import re


def parse_money(value):
    """Convert common Colombian/international money strings to float.

    Examples:
      $29.900,00 -> 29900.00
      1.250.000 -> 1250000.00
      1,250,000.50 -> 1250000.50
      250.000- -> -250000.00
    """
    raw = '' if value is None else str(value).strip()
    if not raw:
        raise ValueError('El valor monetario está vacío.')
    negative = raw.startswith('-') or raw.endswith('-') or (raw.startswith('(') and raw.endswith(')'))
    cleaned = re.sub(r'[^0-9,.]', '', raw)
    if not cleaned:
        raise ValueError(f'El valor "{raw}" no contiene dígitos.')
    if ',' in cleaned and '.' in cleaned:
        if cleaned.rfind(',') > cleaned.rfind('.'):
            cleaned = cleaned.replace('.', '').replace(',', '.')
        else:
            cleaned = cleaned.replace(',', '')
    elif ',' in cleaned:
        parts = cleaned.split(',')
        cleaned = ''.join(parts) if len(parts[-1]) == 3 and len(parts) > 1 else ''.join(parts[:-1]) + '.' + parts[-1]
    elif '.' in cleaned:
        parts = cleaned.split('.')
        if len(parts) > 2 or (len(parts[-1]) == 3 and len(parts) > 1):
            cleaned = ''.join(parts)
    try:
        number = float(cleaned)
    except ValueError as exc:
        raise ValueError(f'No fue posible convertir "{raw}" a número.') from exc
    return -number if negative else number
