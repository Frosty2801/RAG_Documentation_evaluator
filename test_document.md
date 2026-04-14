# Guía de Desarrollo con Python

## Introducción a Python

Python es un lenguaje de programación de alto nivel, interpretado y de propósito general. Fue creado por Guido van Rossum y lanzado por primera vez en 1991.

### Características principales

- **Sintaxis clara y legible**: Python enfatiza la legibilidad del código
- **Tipado dinámico**: No necesitas declarar tipos de variables explícitamente
- **Multiplataforma**: Funciona en Windows, macOS, Linux y más
- **Gran ecosistema**: Amplia colección de bibliotecas y frameworks

## Estructuras de datos básicas

### Listas
Las listas son colecciones ordenadas y mutables de elementos.

```python
# Crear una lista
numeros = [1, 2, 3, 4, 5]

# Agregar elementos
numeros.append(6)

# Acceder a elementos
primer_elemento = numeros[0]
```

### Diccionarios
Los diccionarios almacenan pares clave-valor.

```python
# Crear un diccionario
persona = {
    "nombre": "Ana",
    "edad": 25,
    "ciudad": "Madrid"
}

# Acceder a valores
nombre = persona["nombre"]
```

## Programación orientada a objetos

Python soporta programación orientada a objetos con clases y objetos.

```python
class Persona:
    def __init__(self, nombre, edad):
        self.nombre = nombre
        self.edad = edad

    def saludar(self):
        return f"Hola, soy {self.nombre}"

# Crear una instancia
persona1 = Persona("Carlos", 30)
print(persona1.saludar())
```

## Manejo de archivos

Python facilita el trabajo con archivos.

```python
# Escribir en un archivo
with open('archivo.txt', 'w') as f:
    f.write("Hola, mundo!")

# Leer un archivo
with open('archivo.txt', 'r') as f:
    contenido = f.read()
    print(contenido)
```

## Conclusión

Python es una excelente opción para principiantes y expertos por igual. Su simplicidad y versatilidad lo hacen ideal para una amplia gama de aplicaciones, desde desarrollo web hasta análisis de datos y aprendizaje automático.