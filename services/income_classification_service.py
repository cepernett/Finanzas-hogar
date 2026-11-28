KEYWORDS = [
    (('SALARIO','NOMINA','SUELDO'), 'Ingresos', 'Salario', .95),
    (('BONO','INCENTIVO','RESULTADOS'), 'Ingresos', 'Bonos', .90),
    (('PLUXEE','ALIMENTACION'), 'Ingresos', 'Beneficios laborales', .75),
    (('ESTUDIO','AUXILIO EDUCATIVO'), 'Educación', 'Estudio no formal', .80),
    (('PRIMA VACACIONES','PRIMA DE VACACIONES'), 'Ingresos', 'Prima de vacaciones', .90),
    (('DIVIDENDO',), 'Ingresos', 'Dividendos', .90),
    (('COMISION',), 'Ingresos', 'Comisiones', .85),
    (('INTERES',), 'Ingresos', 'Rendimientos financieros', .90),
]


def suggest_income(description):
    text = str(description or '').upper()
    for words, category, subcategory, confidence in KEYWORDS:
        if any(word in text for word in words):
            return category, subcategory, confidence
    return 'Ingresos', 'Otros ingresos', .30
