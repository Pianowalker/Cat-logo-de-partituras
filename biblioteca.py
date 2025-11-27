import json

from pathlib import Path




class Libro:
    TIPOS_VALIDOS = frozenset({"partitura","compilación","teoría"})

    def __init__(self, tipo, titulo, instrumentos=None, autor=None, descripcion=None, piezas=None):
        if tipo not in Libro.TIPOS_VALIDOS:
            raise ValueError(f"tipo inválido: {tipo}")
        self.tipo = tipo
        self.titulo = titulo
        if instrumentos is None:
            self.instrumentos = None
        elif isinstance(instrumentos, str):
            self.instrumentos = [instrumentos]
        else:
            self.instrumentos = list(instrumentos)
        self.autor = autor
        self.descripcion = descripcion
        self.piezas = piezas if piezas is not None else []

    def __str__(self):
        if self.tipo == "partitura":
            return f"[PART] {self.titulo} — {self.autor or 'Autor desconocido'}"
        elif self.tipo == "compilación":
            return f"[COMP] {self.titulo} — {self.autor or 'Autor desconocido'}"
        elif self.tipo == "teoría":
            return f"[TEOR] {self.titulo} — {self.autor or 'Autor desconocido'}"
        return f"[OTRO] {self.titulo}"
    
    def detalles_str(self, nombre_bibliorato: str = None) -> str:
        lineas = ["— Detalles del libro —"]
        if nombre_bibliorato:
            lineas.append(f"Bibliorato: {nombre_bibliorato}")
        lineas.append(f"Título: {self.titulo}")
        lineas.append(f"Tipo: {self.tipo}")
        lineas.append(f"Autor: {self.autor or 'Autor desconocido'}")
        lineas.append(f"Instrumentos: {', '.join(self.instrumentos) if self.instrumentos else '—'}")
        lineas.append(f"Descripción: {self.descripcion or '—'}")

        if self.piezas:
            lineas.append("Piezas:")
            for i, p in enumerate(self.piezas, start=1):
                lineas.append(f"  {i}. {p}")


        return "\n".join(lineas)


    def to_dict(self):
        return {
            "tipo": self.tipo,
            "titulo": self.titulo,
            "instrumentos": self.instrumentos,
            "autor": self.autor,
            "descripcion": self.descripcion,
            "piezas": self.piezas
            }
    
    @classmethod
    def from_dict(cls, data):
        return cls(
            tipo=data["tipo"],
            titulo=data["titulo"],
            instrumentos=data.get("instrumentos"),
            autor=data.get("autor"),
            descripcion=data.get("descripcion"),
            piezas=data.get("piezas", [])
            )




class Bibliorato:
    def __init__(self, nombre, libros=None):
        self.nombre = nombre
        self.libros = list(libros) if libros is not None else []

    def cambiar_nombre(self, nuevo_nombre):
        self.nombre = nuevo_nombre

    def agregar_libro(self, libro):
        self.libros.append(libro)

    def listar_libros(self):
        return [str(libro) for libro in self.libros]
    
    def eliminar_libro(self, titulo):
        for libro in self.libros:
            if libro.titulo.lower().strip() == titulo.lower().strip():
                self.libros.remove(libro)
                return True
        return False

    def eliminar_libro_por_indice(self, i1: int) -> bool:
        if 1 <= i1 <= len(self.libros):
            self.libros.pop(i1 - 1)
            return True
        return False
    
    def to_dict(self):
            return {
                "nombre": self.nombre,
                "libros": [libro.to_dict() for libro in self.libros]
            }
        
    @classmethod
    def from_dict(cls, data):
        libros = [Libro.from_dict(libro_data) for libro_data in data.get("libros", [])]
        return cls(nombre=data["nombre"], libros=libros)
        

class Biblioteca:
    def __init__(self, biblioratos=None, path=None):
        self.biblioratos = biblioratos if biblioratos is not None else []
        # si no me pasan nada, creo una ruta por defecto
        base = Path(__file__).parent
        self.path = Path(path) if path else base / "Biblioteca.json"
        self._dirty = False

    def agregar_bibliorato(self, bibliorato):
        self.biblioratos.append(bibliorato)
        

    def listar_biblioratos(self):
        # Ordenar biblioratos alfabéticamente por nombre
        biblioratos_ordenados = sorted(self.biblioratos, key=lambda b: b.nombre.lower())
        return [(i + 1, b.nombre) for i, b in enumerate(biblioratos_ordenados)]

    
    def cambiar_nombre(self, nuevo_nombre):
        self.nombre = nuevo_nombre
        



    
    def eliminar_bibliorato(self, indice: int) -> bool:
        if 1 <= indice <= len(self.biblioratos):
            self.biblioratos.pop(indice - 1)
            
            return True
        return False
                
    def to_dict(self):
        return {"biblioratos": [biblio.to_dict() for biblio in self.biblioratos]}
    
    @classmethod
    def from_dict(cls, data):
        biblioratos = [Bibliorato.from_dict(biblio_data) for biblio_data in data.get("biblioratos", [])]
        return cls(biblioratos=biblioratos)
    
    def guardar_json(self, path=None):
        destino = Path(path) if path else self.path
        destino.parent.mkdir(parents=True, exist_ok=True)  # aseguro carpeta
        with open(destino, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, indent=4, ensure_ascii=False)

    @classmethod
    def cargar_json(cls, path=None, default=None):
        if default is None:
            default = {"biblioratos": []}
        base = Path(__file__).parent
        destino = Path(path) if path else base / "Biblioteca.json"

        try:
            with open(destino, "r", encoding="utf-8") as f:
                data = json.load(f)
            return cls.from_dict(data), None
        except FileNotFoundError:
            return cls.from_dict(default), f"[AVISO] No se encontró {destino.name}. Se creó biblioteca vacía."
        except json.JSONDecodeError:
            backup = destino.with_suffix(".corrupt.json")
            destino.rename(backup)
            return cls.from_dict(default), f"[AVISO] {destino.name} estaba corrupto. Se renombró a {backup.name} y se inició vacío."
        #Hay que revisar cómo devolver los mensajes de error en la parte interactiva.

    def buscar_libros(self, query):
        resultados = []
        q = query.lower().strip()

        for i_b, b in enumerate(self.biblioratos, start=1):
            for i_l, libro in enumerate(b.libros, start=1):
                titulo = (libro.titulo or "").lower()
                autor = (libro.autor or "").lower()
                descripcion = (libro.descripcion or "").lower()
                instrumentos = ", ".join(libro.instrumentos).lower() if libro.instrumentos else ""
                piezas_texto = " ".join(libro.piezas).lower() if libro.piezas else ""

                if (
                    q in titulo
                    or q in autor
                    or q in descripcion
                    or q in instrumentos
                    or q in piezas_texto
                ):
                    resultados.append((i_b, i_l, b.nombre, libro))

        return resultados  # lista vacía si no encontró nada




    