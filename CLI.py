from biblioteca import Biblioteca, Bibliorato, Libro

def eliminar_bibliorato_cli(biblio: Biblioteca):
    while True:  # elegir bibliorato
        if not biblio.biblioratos:
            print("No hay biblioratos para eliminar.")
            return  # no hay nada que hacer

        # Mostrar lista ordenada alfabéticamente
        biblioratos_ordenados = sorted(biblio.biblioratos, key=lambda b: b.nombre.lower())
        for i, b in enumerate(biblioratos_ordenados, start=1):
            print(f"{i}. {b.nombre}")

        entrada = input("Número a eliminar (o 'c' para cancelar): ").strip().lower()
        if entrada == "c":
            print("Acción cancelada. Volviendo al menú.")
            return  # salís de esta acción y volvés al menú principal

        try:
            numero = int(entrada)
        except ValueError:
            print("Debe ingresar un número válido.\n")
            continue  # reintenta elegir

        if not (1 <= numero <= len(biblioratos_ordenados)):
            print("Número fuera de rango.\n")
            continue  # reintenta elegir

        b = biblioratos_ordenados[numero - 1]
        # Obtener el índice real en la lista original
        indice_real = biblio.biblioratos.index(b) + 1

        # Confirmación
        while True:
            print(f"\nSeleccionado: {b.nombre}")
            conf = input("¿Eliminar? S/N (o 'c' para cancelar): ").strip().lower()

            if conf == "s":
                ok = biblio.eliminar_bibliorato(indice_real)
                if ok:
                    print(f"Se eliminó '{b.nombre}'.")
                    biblio._dirty = True
                else:
                    print("No se pudo eliminar (quizá cambió la lista).")
                return  # acción terminada → volvés al menú

            elif conf == "n":
                # No confirma esta selección → volver a la lista sin salir de la función
                print("No se eliminó. Podés elegir otro.\n")
                break  # rompe el bucle de confirmación y vuelve a elegir número

            elif conf == "c":
                print("Acción cancelada. Volviendo al menú.")
                return  # cancela por completo y vuelve al menú

            else:
                print("Respuesta inválida. Usá S/N/C.")

def pedir_piezas_linea_a_linea(titulo_bloque="Piezas") -> list | None:
    print(f"\n{titulo_bloque}")
    print("Escribí UNA pieza por línea.")
    print("Dejá vacío y apretá Enter para terminar.\n")

    piezas = []
    while True:
        texto = input(f"Pieza {len(piezas) + 1}: ").strip()
        if not texto:
            break
        piezas.append(texto)

    return piezas or None



def editar_libro_cli(biblio: Biblioteca, i_b: int, i_l: int):
    b = biblio.biblioratos[i_b - 1]
    libro = b.libros[i_l - 1]

    while True:
        print("\nAcciones sobre el libro:")
        print("[E]ditar  [D]elete (eliminar)  [V]olver")
        op = input("> ").strip().lower()

        match op:
            case "v":
                return
            case "d":
                conf = input(f"¿Eliminar '{libro.titulo}'? S/N: ").strip().lower()
                if conf == "s":
                    ok = b.eliminar_libro_por_indice(i_l)
                    if ok:
                        print("Libro eliminado.")
                        biblio._dirty = True
                        return
                    else:
                        print("No se pudo eliminar (índice inválido).")
                else:
                    print("Cancelado.")
            case "e":
                # Mini menú de campos
                print("\n¿Qué querés editar?")
                print("1. Título")
                print("2. Autor")
                print("3. Tipo (partitura/compilacion/teoria)")
                print("4. Instrumentos (coma-separados)")
                print("5. Descripción")
                print("6. Piezas (coma-separadas)")
                print("7. Cambiar bibliorato")
                sub = input("> ").strip()


                match sub:
                    case "1":
                        nuevo = input("Nuevo título: ").strip()
                        if nuevo:
                            libro.titulo = nuevo
                            print("Título actualizado.")
                            biblio._dirty = True
                        else:
                            print("No puede estar vacío.")
                    case "2":
                        libro.autor = (input("Nuevo autor (vacío = desconocido): ").strip() or None)
                        print("Autor actualizado.")
                        biblio._dirty = True
                    case "3":
                        t = input("Nuevo tipo: ").strip().lower()
                        if t in Libro.TIPOS_VALIDOS:
                            libro.tipo = t
                            print("Tipo actualizado.")
                            biblio._dirty = True
                        else:
                            print(f"Tipo inválido. Válidos: {sorted(Libro.TIPOS_VALIDOS)}")
                    case "4":
                        crudo = input("Instrumentos separados por coma (vacío = ninguno): ").strip()
                        if crudo:
                            # parseo básico
                            instrumentos = [s.strip() for s in crudo.split(",") if s.strip()]
                            libro.instrumentos = instrumentos or None
                        else:
                            libro.instrumentos = None
                        print("Instrumentos actualizados.")
                        biblio._dirty = True
                    case "5":
                        desc = input("Nueva descripción (vacío = ninguna): ").strip()
                        libro.descripcion = desc or None
                        print("Descripción actualizada.")
                        biblio._dirty = True
                    case "6":
                        print("\nPiezas actuales:")
                        if libro.piezas:
                            for i, p in enumerate(libro.piezas, start=1):
                                print(f"  {i}. {p}")
                        else:
                            print("  — (ninguna)")

                        nuevas_piezas = pedir_piezas_linea_a_linea("Nueva lista de piezas")
                        # Si el usuario solo aprieta Enter, nuevas_piezas será None → dejamos [] explícito o None
                        libro.piezas = nuevas_piezas or []

                        print("Piezas actualizadas.")
                        biblio._dirty = True

                    case "7":
                        # Cambiar bibliorato
                        if len(biblio.biblioratos) <= 1:
                            print("No hay otros biblioratos disponibles para mover el libro.")
                            continue
                        
                        print(f"\nBibliorato actual: {b.nombre}")
                        print("\nBiblioratos disponibles:")
                        disponibles = []
                        biblioratos_ordenados = sorted(biblio.biblioratos, key=lambda x: x.nombre.lower())
                        for biblio_dest in biblioratos_ordenados:
                            if biblio_dest != b:  # Excluir el bibliorato actual
                                disponibles.append(biblio_dest)
                                print(f"{len(disponibles)}. {biblio_dest.nombre}")
                        
                        if not disponibles:
                            print("No hay otros biblioratos disponibles.")
                            continue
                        
                        entrada = input("\nNúmero del bibliorato destino (o 'c' para cancelar): ").strip().lower()
                        if entrada == "c":
                            print("Cancelado.")
                            continue
                        
                        try:
                            num_dest = int(entrada)
                        except ValueError:
                            print("Debe ingresar un número válido.")
                            continue
                        
                        if not (1 <= num_dest <= len(disponibles)):
                            print("Número fuera de rango.")
                            continue
                        
                        biblio_destino = disponibles[num_dest - 1]
                        conf = input(f"¿Mover '{libro.titulo}' a '{biblio_destino.nombre}'? S/N: ").strip().lower()
                        if conf == "s":
                            # Remover del bibliorato actual
                            b.libros.remove(libro)
                            # Agregar al bibliorato destino
                            biblio_destino.agregar_libro(libro)
                            print(f"Libro movido a '{biblio_destino.nombre}'.")
                            biblio._dirty = True
                            return  # Salir de la función de edición ya que el libro cambió de bibliorato
                        else:
                            print("Cancelado.")

                    case _:
                        print("Opción inválida.")
            case _:
                print("Opción inválida.")



def buscar_libro_cli(biblio: Biblioteca):
    while True:
        entrada = input("Escribí texto a buscar (título/autor/descr./pieza) o 'm' para menú:\n> ").strip()
        if entrada.lower() == "m":
            return

        resultados = biblio.buscar_libros(entrada)
        if not resultados:
            print("No se encontró ningún libro.\n")
            # ofrecer reintento o menú
            while True:
                elec = input("Nueva búsqueda [I] / Menú [M]: ").strip().lower()
                if elec == "i":
                    break              # vuelve al while externo y pide otro término
                elif elec == "m":
                    return
                else:
                    print("Opción inválida.")
            continue
        while True:
            print("\nResultados:")
            for i, (i_b, i_l, nombre_b, libro) in enumerate(resultados, start=1):
                print(f"{i}. [{nombre_b}] {str(libro)}")
            print()

            op = input("Elegí un número para ver detalles, o 'm' para menú: ").strip().lower()
            if op == "m":
                return
            try:
                n = int(op)
            except ValueError:
                print("Ingresá un número válido.")
                continue

            if not (1 <= n <= len(resultados)):
                print("Número fuera de rango.")
                continue

            i_b, i_l, nombre_b, libro = resultados[n - 1]
            print(libro.detalles_str(nombre_b))
            input("\nEnter para continuar...")
            # abrir submenú de acciones
            editar_libro_cli(biblio, i_b, i_l)

            
    
def listar_libros_cli(biblio: Biblioteca):
    # elegir bibliorato
    while True:
        print("\nSeleccione el número del bibliorato del que quiere ver los libros:\n")
        biblioratos_ordenados = sorted(biblio.biblioratos, key=lambda b: b.nombre.lower())
        for i, b in enumerate(biblioratos_ordenados, start=1):
            print(f"{i}. {b.nombre}")

        entrada = input("\nNúmero de bibliorato (o 'm' para menú): ").strip().lower()
        if entrada == "m":
            return
        try:
            num = int(entrada)
        except ValueError:
            print("Debe ingresar un número válido.")
            continue

        if not (1 <= num <= len(biblioratos_ordenados)):
            print("Número fuera de rango.")
            continue

        b = biblioratos_ordenados[num - 1]
        break  # número válido → salimos del primer while

    if not b.libros:
        print(f"El bibliorato '{b.nombre}' está vacío.")
        return

    # navegación dentro del bibliorato
    while True:
        print(f"\nLibros en '{b.nombre}':")
        for i, texto in enumerate(b.listar_libros(), start=1):
            print(f"{i}. {texto}")
        print()

        op = input("Elegí un número para ver opciones, o 'm' para volver: ").strip().lower()
        if op == "m":
            return
        try:
            n = int(op)
        except ValueError:
            print("Ingresá un número válido.")
            continue

        if not (1 <= n <= len(b.libros)):
            print("Número fuera de rango.")
            continue

        libro = b.libros[n - 1]
        print(libro.detalles_str(b.nombre))

        # Submenú: Ver detalles / Editar / Eliminar / Volver
        while True:
            print("\nAcciones:")
            print("[E]ditar  [D]elete (eliminar)  [V]olver a la lista")
            acc = input("> ").strip().lower()

            match acc:
                case "v":
                    break  # 🔁 vuelve a la lista de libros
                case "d":
                    conf = input(f"¿Eliminar '{libro.titulo}'? S/N: ").strip().lower()
                    if conf == "s":
                        ok = b.eliminar_libro_por_indice(n)
                        if ok:
                            print("Libro eliminado.")
                            biblio._dirty = True
                        else:
                            print("No se pudo eliminar (índice inválido).")
                        break  # vuelve a la lista actualizada
                    else:
                        print("Cancelado.")
                        break
                case "e":
                    editar_libro_cli(biblio, num, n)
                    break
                case _:
                    print("Opción inválida.")


def pedir_tipo_estricto():
    validos = sorted(Libro.TIPOS_VALIDOS)
    while True:
        print("Tipos válidos:", " / ".join(validos))
        t = input("Tipo: ").strip().lower()
        if t in Libro.TIPOS_VALIDOS:
            return t
        print("Tipo inválido. Probá otra vez.\n")


def agregar_libro_cli(biblio: Biblioteca):
    print("\n— Agregar libro —")

    if not biblio.biblioratos:
        print("No hay biblioratos. Primero agregá uno.\n")
        return

    titulo = input("Título: ").strip()
    if not titulo:
        print("Título vacío, cancelado.\n")
        return

    tipo = pedir_tipo_estricto()   # más adelante podés pasar a la versión flexible con unicodedata

    autor = input("Autor (vacío = desconocido): ").strip() or None

    crudo_instr = input("Instrumentos (coma-separados, vacío = ninguno): ").strip()
    instrumentos = [s.strip() for s in crudo_instr.split(",") if s.strip()] if crudo_instr else None

    piezas = pedir_piezas_linea_a_linea("Piezas (una por línea, Enter vacío para terminar)")

    descripcion = input("Descripción (vacío = ninguna): ").strip() or None

    libro = Libro(
        tipo=tipo,
        titulo=titulo,
        autor=autor,
        instrumentos=instrumentos,
        descripcion=descripcion,
        piezas=piezas,
)


    while True:
        print("\nSeleccione el número del bibliorato al que pertenece este libro:\n")
        biblioratos_ordenados = sorted(biblio.biblioratos, key=lambda b: b.nombre.lower())
        for i, b in enumerate(biblioratos_ordenados, start=1):
            print(f"{i}. {b.nombre}")


        entrada = input("\nNúmero de bibliorato (o 'c' para cancelar): ").strip().lower()
        if entrada == "c":
            while True:
                conf = input("¿Seguro que desea cancelar? S/N: ").strip().lower()
                if conf == "s":
                    return
                elif conf == "n":
                    break
                else:
                    print("Debe escribir S o N")
                    continue

        try:
            num = int(entrada)
        except ValueError:
            print("Debe ingresar un número válido.")
            continue

        if not (1 <= num <= len(biblioratos_ordenados)):
            print("Número fuera de rango.")
            continue

        b = biblioratos_ordenados[num - 1]
        b.agregar_libro(libro)
        print(f"Libro agregado a '{b.nombre}'.\n")
        biblio._dirty = True
        return
    
def guardar_cambios(biblio: Biblioteca):
    try:
        biblio.guardar_json()
        print("Los datos se guardaron correctamente.\n")
        biblio._dirty = False
    except Exception as e:
        print(f"Ocurrió un error al guardar: {e}")

def salir(biblio: Biblioteca):
    if biblio._dirty:
        print("\nHay cambios sin guardar.")
        resp = input("¿Querés guardarlos antes de salir? (S/N): ").strip().lower()
        if resp == "s":
            try:
                biblio.guardar_json()
                print("Datos guardados. ¡Hasta pronto!")
                return True
            except Exception as e:
                print(f"Error al guardar: {e}")
                return False
        elif resp == "n":
            print("Saliendo sin guardar cambios.")
            return True
        else:
            print("Opción inválida. Cancelando salida.")
            return False
    else:
        print("No hay cambios pendientes. ¡Hasta pronto!")
        return True

def listar_biblioratos_cli(biblio: Biblioteca):
    for i, nombre in biblio.listar_biblioratos():
        print(f"{i}. {nombre}")

def agregar_bibliorato_cli(biblio: Biblioteca):
    while True:
        nombre = input("Escriba el nombre del bibliorato: ").strip()
        if not nombre:
            print("El nombre debe tener al menos un carácter.\n")
        else:
            bibliorato = Bibliorato(nombre)
            biblio.agregar_bibliorato(bibliorato)
            print(f"El bibliorato '{nombre}' fue agregado correctamente.\n")
            biblio._dirty = True
            return
        
def cambiar_nombre_cli(biblio: Biblioteca):
    while True:
        if not biblio.biblioratos:
            print("No hay biblioratos para renombrar.")
            return
        # Mostrar lista ordenada alfabéticamente
        biblioratos_ordenados = sorted(biblio.biblioratos, key=lambda b: b.nombre.lower())
        for i, b in enumerate(biblioratos_ordenados, start=1):
            print(f"{i}. {b.nombre}")

        try:
            numero = int(input("Escriba el número del bibliorato que desea modificar: ").strip())
            if not (1 <= numero <= len(biblioratos_ordenados)):
                print("Ese no es un número válido\n")
                continue

            b = biblioratos_ordenados[numero - 1]  # ← corrección 1-based
            nombre_viejo = b.nombre

            while True:
                print(f"\nEl bibliorato seleccionado es: {nombre_viejo}")
                comprobacion = input("Si es correcto, escriba S. Si es incorrecto escriba N: \n> ").strip().lower()

                if comprobacion == "s":
                    nuevo_nombre = input("Escriba el nuevo nombre del bibliorato: ").strip()
                    if not nuevo_nombre:
                        print("El nombre no puede estar vacío.\n")
                        continue

                    # para evitar duplicados:
                    if any(x.nombre.lower().strip() == nuevo_nombre.lower()
                           for x in biblio.biblioratos):
                        print("Ya existe un bibliorato con ese nombre.\n")
                        continue

                    print(f"El nombre del bibliorato se cambiará a: {nuevo_nombre}")
                    while True:
                        confirmacion = input("¿Confirma que desea cambiar el nombre? S/N: ").strip().lower()
                        if confirmacion == "s":
                            b.cambiar_nombre(nuevo_nombre)  # usa el método del Bibliorato
                            print(f"El nombre del bibliorato se ha cambiado a '{nuevo_nombre}' correctamente")
                            biblio._dirty = True
                            return
                        elif confirmacion == "n":
                            break
                        else:
                            print("Eso no es una respuesta válida\n")

                elif comprobacion == "n":
                    print()
                    break
                else:
                    print("Esa no es una respuesta válida.\n")

        except ValueError:
            print("Debe escribir un número entero\n")

def menu_principal(biblio: Biblioteca):
    while True:
        if not biblio.biblioratos:
            print("La biblioteca aún no tiene biblioratos registrados")
        else:
            print("La biblioteca contiene los siguientes biblioratos:\n")
            listar_biblioratos_cli(biblio)
            print()
        print("\nEscriba el número de la opción deseada:\n")
        print("1. Agregar bibliorato")
        print("2. Cambiar nombre de bibliorato")
        print("3. Eliminar bibliorato")
        print("4. Ver lista de libros de un bibliorato")
        print("5. Buscar libro")
        print("6. Agregar libro")
        print("7. Guardar cambios")
        print("8. Salir")

        opcion = input("> ").strip()

        match opcion:
                case "1":
                    agregar_bibliorato_cli(biblio) 
                case "2":
                    cambiar_nombre_cli(biblio)
                    print()
                case "3":
                    eliminar_bibliorato_cli(biblio)
                case "4":
                    listar_libros_cli(biblio)
                case "5":
                    buscar_libro_cli(biblio)
                case "6":
                    agregar_libro_cli(biblio)#Terminado
                case "7":
                    guardar_cambios(biblio)
                case "8":
                    salida = salir(biblio)
                    if salida:
                        break
                    else:
                        continue
                case _:
                    print("Opción no válida. Intente otra vez.")

def main():
    biblio, msg = Biblioteca.cargar_json()
    if msg:
        print(msg)
    print("Biblioteca cargada correctamente.")
    menu_principal(biblio)

if __name__ == "__main__":
    main()




        












