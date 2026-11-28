from services.database import read


def catalog():
    data = read('cuentas')
    if data.empty:
        return [], [], []
    owners = sorted(x for x in data.propietario.dropna().astype(str).unique() if x.strip())
    entities = sorted(x for x in data.entidad.dropna().astype(str).unique() if x.strip())
    accounts = sorted(x for x in data.nombre.dropna().astype(str).unique() if x.strip())
    return owners, entities, accounts


def account_for(owner='', entity=''):
    data = read('cuentas')
    if data.empty:
        return []
    result = data.copy()
    if owner:
        result = result[result.propietario.astype(str) == str(owner)]
    if entity:
        result = result[result.entidad.astype(str) == str(entity)]
    return sorted(result.nombre.dropna().astype(str).unique())
