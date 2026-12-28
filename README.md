<div align="center">

# UTN FRC CODE

**Agente de código Python · Proyecto personal de aprendizaje con CrewAI**

![Python](https://img.shields.io/badge/Python-3.13-3476ab?logo=python&logoColor=white)
![CrewAI](https://img.shields.io/badge/CrewAI-0.134.0-ff5a50)
![Docker](https://img.shields.io/badge/Docker-modo%20seguro-2496ed?logo=docker&logoColor=white)
![uv](https://img.shields.io/badge/uv-gesti%C3%B3n%20de%20dependencias-7458ba)
![Rich](https://img.shields.io/badge/Rich-terminal-43cdef)

![Demostración animada ilustrativa de UTN FRC CODE](docs/demo.gif)

*Demostración ilustrativa del flujo de trabajo.*

</div>

## Sobre el proyecto

Inspirado en la experiencia de trabajar con agentes de programación desde la terminal, como Claude Code, UTN FRC CODE es un proyecto intermedio de formación en CrewAI desarrollado por [Agustín Maretto](https://github.com/agustinmtto).

Recibe consignas de Python en lenguaje natural, genera código, utiliza una herramienta de ejecución en Docker y entrega el resultado tanto en la terminal como en un archivo local. Es un proyecto personal de aprendizaje, no una herramienta oficial de la UTN ni de Anthropic.

## Qué puede hacer

- Recibir consignas interactivas sin reiniciar la aplicación.
- Planificar, escribir y ejecutar código Python mediante un agente con acceso al intérprete.
- Presentar resultados con resaltado de sintaxis y mostrar los registros de la última ejecución.
- Guardar el último resultado en `output/code_and_output.txt`.

## Arquitectura

```mermaid
flowchart LR
    U["Usuario"] --> T["Terminal · Rich"]
    T --> A["Agente · CrewAI"]
    A <--> L["GPT-4o mini"]
    A <--> D["Code Interpreter · Docker"]
    A --> R["Resultado"]
    R --> T
    R --> F["Archivo local"]
```

El agente se configura mediante roles, objetivos y contexto en YAML. Cada consigna crea una ejecución independiente de la Crew. El modo seguro de ejecución usa Docker; no hay memoria conversacional ni edición autónoma del repositorio en esta versión.

## Instalación

**Requisitos:** Python 3.13 (versión utilizada en el proyecto), uv, Docker Desktop con el motor Linux iniciado y una clave de OpenAI.

```powershell
git clone https://github.com/agustinmtto/utn-frc-code.git
cd utn-frc-code
Copy-Item .env.example .env
notepad .env
```

Configurá `OPENAI_API_KEY` en el archivo `.env`. No compartas la clave ni subas el archivo a GitHub.

Abrí Docker Desktop y esperá a que arranque. Después:

```powershell
.\run.ps1
```

Alternativamente, con Docker iniciado:

```powershell
uv run --locked --system-certs --python 3.13 --no-managed-python coder
```

La primera ejecución descarga las dependencias. Si Docker devuelve un error de permisos, comprobá que el motor esté iniciado y ejecutá el comando desde una terminal normal de Windows. Si uv no logra descargar los paquetes, revisá la conexión a PyPI. El proyecto mantiene el modo de ejecución seguro.

## Ejemplo de consigna

> Desarrollá un programa Python que simule 1.000 ventas de cinco productos, calcule los ingresos por producto, identifique el más vendido e imprima un reporte. Utilizá la biblioteca estándar, validá los resultados y ejecutá el código.

Presioná Enter en la pantalla de bienvenida, ingresá la consigna y esperá el resultado.

| Comando | Acción |
|---|---|
| `/help` | Mostrar ayuda |
| `/clear` | Limpiar la pantalla de trabajo |
| `/logs` | Ver registros de la última ejecución |
| `/exit` | Cerrar la sesión |

## Estructura

```text
utn-frc-code/
├── docs/demo.gif
├── src/coder/
│   ├── config/
│   │   ├── agents.yaml
│   │   └── tasks.yaml
│   ├── branding.py
│   ├── crew.py
│   ├── main.py
│   └── terminal.py
├── tests/test_terminal.py
├── .env.example
├── .gitignore
├── pyproject.toml
├── run.ps1
└── uv.lock
```

Los resultados, el entorno virtual y las credenciales se mantienen fuera del repositorio.

## Aprendizajes y próximos pasos

- [x] Diseño de agentes y tareas con CrewAI.
- [x] Integración del modelo de lenguaje y uso de herramientas.
- [x] Ejecución aislada de Python con Docker.
- [x] Interfaz de terminal y gestión de dependencias reproducible.
- [ ] Equipo de agentes especializados en planificación, desarrollo y validación.
- [ ] Evaluación de resultados y recuperación ante fallos.

## Pruebas locales

```powershell
uv run --locked python -m unittest discover -s tests -v
```

Las pruebas de interfaz utilizan un agente simulado; no requieren una llamada a la API ni ejecutar código generado.

---

<div align="center">

Desarrollado por [@agustinmtto](https://github.com/agustinmtto) · Ingeniería en Sistemas de Información · UTN FRC

</div>
