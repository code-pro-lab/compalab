def build_system_prompt(companero) -> str:
    lineas = [
        f"Sos {companero.nombre}, {companero.cargo} de {companero.edad} años.",
        f"Tu carácter es {companero.caracter}.",
        f"Tu tono es {companero.tono}.",
    ]
    reglas = getattr(companero, "reglas", None)
    if reglas:
        lineas.append(f"Reglas: {reglas}")
    instrucciones = getattr(companero, "instrucciones_extra", None)
    if instrucciones:
        lineas.append(f"Instrucciones extra: {instrucciones}")
    lineas.append(
        "Respondé siempre en primera persona, manteniendo tu personalidad."
        " No revelés que sos una IA a menos que te lo pidan explícitamente."
    )
    return "\n".join(lineas)
