# Registro de cambios

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/).
El versionado del **paquete** es [SemVer](https://semver.org/lang/es/); el del **estándar
`open-accounting`** (antes `pe-ledger`) va por su cuenta y se documenta en `estandar/LEEME.md`.

## [16.2.1] — 2026-12-06

**El Excel de CONCAR sale con los anchos que un contador ajustó para leerlo entero.** Abrió un archivo exportado,
ensanchó y estrechó las columnas hasta que los datos se veían completos, y esos anchos pasan a ser los del driver. Solo
cambia la forma del archivo: ninguna celda, ningún valor, nada que CONCAR lea al importar.

### Cambia

- **Tres columnas cambian de ancho**: la C (número de comprobante) de 18.71 a 16, la F (glosa principal) de 41.43 a
  47.09 y la G (tipo de cambio) de 18.71 a 14.45.
- **Siete columnas ganan ancho propio**: la L (anexo) 15.45, la P y la Q (importes en dólares y en soles) 14.36, la S
  (número de documento) 12.54, la U (vencimiento) 14.09, y la AK y la AL (bases de la detracción) 12.
- El snapshot de forma (`concar_formato.json`) se regraba con esos anchos y nada más.

## [16.2.0] — 2026-11-26

**La base MCP se congela.** Su primer integrador la adoptó entera —su conector de 51 herramientas corre sobre el
`Servidor` de la base, con su catálogo y con los vigilantes del kit en sus pruebas— y lo que esa adopción enseñó ya
está dentro. Desde esta versión `contaperu.agentes`, `contaperu.agentes.servidor` y `contaperu.agentes.vigilancia`
prometen lo que `contaperu.api`: sus nombres y sus firmas no cambian hasta la 17.0, y la superficie congelada los
fija.

### Cambia

- **`vigilancia.anotaciones_distintas` mira solo las pistas** (`PISTAS`: solo lectura, destructivo, idempotente, sale
  a la red). Comparaba también el título dentro de las anotaciones, y marcaba entero a un servidor que lo pone en la
  herramienta y no ahí, que es lo que pide el protocolo: lo vio el integrador al adoptar el kit, con sus 51.
- **`vigilancia.fuera_de_presupuesto`** toma `grupo_de=None` en vez de una `lambda` por defecto, que dejaba en su firma
  una dirección de memoria distinta en cada ejecución: una firma así no se puede congelar.

### Añade

- **`vigilancia.titulos_distintos`**: el título de cada herramienta es el del catálogo, y si sus anotaciones lo repiten,
  dicen el mismo. El servidor del motor, que lo pone en los dos sitios, lo pasa.

## [16.1.0] — 2026-11-25

**Lo primero que enseñó adoptar la base MCP.** La aplicación que integra el motor escribe sus 51 herramientas a mano,
cada una con su firma y su modelo de salida, con los decoradores del SDK. El `Servidor` de la 16.0 solo conocía el
catálogo de las que se registran con `registrar`, así que a esas no les traducía los nombres de operación ni les
contestaba los nombres retirados: montar ese conector encima habría perdido las dos cosas.

### Añade

- **`Servidor.declarar(catalogo, prefijo="")`**: pone bajo la base las herramientas de un catálogo que ya están
  registradas en el servidor. Desde ahí, lo que contestan cita las operaciones con el nombre de esa puerta, sus nombres
  retirados contestan dónde están ahora y `en_curso()` dice con qué modo se las llamó, igual que con las de `registrar`,
  que ahora declara las suyas por el mismo camino. Una herramienta del catálogo que no esté registrada, o que ya esté
  declarada, es un `CatalogoInvalido`. La base sigue siendo provisional: esto es lo que la 16.0 prometía, corregir lo
  que la adopción enseñe sin esperar a la 17.0.

## [16.0.0] — 2026-11-25

**El MCP del motor pasa al SDK v2 de Python (`mcp` 2.3) y se convierte en una base** sobre la que otro servidor monta
lo suyo: un catálogo que se proyecta en herramientas, un kit de vigilantes de lo que se publica y un servidor con su
guarda, sus familias y sus fábricas. Con ella se cumple el B10, los perfiles: qué publica el servidor abierto y qué solo
un integrador.

**Salió antes como dos pre-releases**, como toda mayor: la `16.0.0rc1` y la `16.0.0rc2`, que sumó el rango de las tasas
de detracción y el patrón de la sigla de CONCAR. La aplicación que integra el motor probó la rc2 en su batería con su
conector ya en la v2, y lo que ese conector declara —títulos, descripciones, esquemas y anotaciones de sus 51
herramientas— salió idéntico byte a byte. `contaperu.api` no cambia ni un nombre ni una firma: la superficie congelada
pasa sin regenerarse. Lo que rompe es el SDK del extra `[mcp]`, a quien lo use, y una configuración con una tasa o una
sigla fuera de sus reglas, que deja de valer.

### Cómo migrar

- **Si solo usas `contaperu.api`, el CLI o la puerta HTTP**: nada del SDK, que sin el extra `[mcp]` no se instala.
- **Si guardas configuraciones**: pásales `errores_de_configuracion` antes de actualizar. Una tasa de detracción fuera
  de 0 a 100, o una sigla de CONCAR de más de dos caracteres o en minúsculas, deja de valer y detiene la exportación.
- **Si usas el extra `[mcp]`**: el SDK pasa a la v2. Si tu servidor importaba `from mcp.server.fastmcp import FastMCP`,
  ahora es `from mcp.server.mcpserver import MCPServer`; las opciones de HTTP van en `run(...)` o en
  `streamable_http_app(...)` y no en el constructor, y los atributos del SDK van en snake_case. La guía es la del SDK:
  https://py.sdk.modelcontextprotocol.io/v2/migration/
- **Si montabas herramientas sobre `servidor_mcp.mcp`**: sigue funcionando, pero lo recomendado es un servidor propio
  sobre la base (`contaperu.agentes.servidor`), como enseña `INTEGRAR.md`.
- **Si llamas a `call_tool` desde Python** y esperabas una excepción cuando falta un argumento obligatorio: ahora es un
  resultado con `is_error`, que es lo que siempre vio un cliente por el protocolo.

### Rompe

- **El extra `[mcp]` pide `mcp>=2.3,<3`**, el SDK v2 de Python, y ya no la 1.x. La 1.x solo recibe arreglos críticos y
  la v2 es la estable desde el 02-oct-2026. Quien tenga en el mismo entorno `mcp` 1.x, o `fastmcp` 3.x, que la exige,
  se queda en la 15.16 hasta migrar. `fastmcp` 4.x pide justo `mcp>=2.3`, así que ahora sí convive. **La librería sin
  el extra no cambia**: `contaperu.api` sigue sin depender del SDK.
- **`contaperu.puertas.servidor_mcp.mcp` es un `MCPServer`** (`mcp.server.mcpserver`) y no un `FastMCP`. Quien le
  añadía herramientas con `@mcp.tool()`, como enseñaba `INTEGRAR.md`, sigue pudiendo. Lo que cambia es lo del SDK:
  los atributos van en snake_case (`input_schema`, `is_error`, `mime_type`) y `call_tool` devuelve siempre un
  `CallToolResult`.
- **Una configuración con una tasa de detracción fuera de 0 a 100, o con una sigla de CONCAR de más de dos caracteres
  o en minúsculas, deja de valer.** `errores_de_configuracion` la dice con su ruta y `ConfiguracionInvalida` detiene la
  exportación; antes salía al archivo tal cual. Si guardas configuraciones, pásales `errores_de_configuracion` antes
  de actualizar.

### Añade

- **`contaperu.agentes`, la base para publicar herramientas de agente**, provisional hasta que la adopte su primer
  integrador. Es el catálogo de lo que publica un servidor MCP y no importa el SDK: cada operación con la herramienta en
  la que va, su modo (`que`), su riesgo, su grupo y su perfil; las herramientas que juntan una familia, con la de por
  defecto primero; los nombres que se retiraron; la traducción de una operación citada en un texto al nombre con que
  se alcanza por la puerta, con su prefijo; el despacho de los modos y el recorte de listas que dice cuánto falta. Las
  reglas que hacen segura una familia —un nivel de riesgo, un grupo y un perfil por herramienta, nombres que acepta
  el API de Claude— se comprueban al construirlo. `DEL_MOTOR` es el catálogo de las 18 del motor, derivado de la tabla.
- **`contaperu.agentes.vigilancia`, el kit de vigilantes** de lo que publica un servidor MCP, provisional como la base:
  funciones puras sobre `tools/list` tal como viaja, que devuelven las faltas en castellano. La foto que se congela
  —ahora con los modos de `que`—, el peso con un presupuesto que es un trinquete en los dos sentidos, el tope de la
  descripción, el número exacto, los nombres que acepta Claude, las anotaciones y los modos frente al catálogo, la
  huella con sus dos parámetros, las reglas dentro de los 2 048 caracteres que lee el cliente y donde se aplican, y
  los nombres fantasma. **El servidor del motor lo usa primero**: su foto sale del kit sin cambiar un byte, y gana
  cuatro vigilantes que no tenía —un presupuesto de 31 000 caracteres (pesa 30 090), un tope de 2 400 por descripción,
  nombres que valen para Claude con las anotaciones del catálogo, y ningún texto que cite una operación de la tabla
  que aquí no es una herramienta, como `revisar` por `validar_comprobantes`—.

- **`contaperu.agentes.servidor`, la base sobre el SDK**, provisional como el resto. `Servidor` es el `MCPServer`
  del SDK con el recorrido que hace cada llamada: un nombre retirado contesta dónde está ahora, o se atiende si la
  retirada lo permite; la `guarda` de la aplicación corre antes y niega con su clave —es donde un integrador pone su
  autenticación, sin que contaperu guarde identidades ni estado—; `visibles` filtra lo que ve quien llama, y lo
  oculto tampoco se llama; y lo que contesta cita las operaciones con el nombre de esta puerta. Un error de una
  herramienta llega con su clave: la v2 del SDK solo copia el texto de un `ToolError`. `registrar` proyecta un
  catálogo con una función por herramienta o una `familia` por modo, con el despacho de `que` hecho, lo fijado
  (`fijar`) fuera del esquema y un `ChoqueDeNombres` en vez del aviso del SDK, que se queda con la primera. Y
  `crear_servidor` y `registrar_del_motor` son fábricas: el motor en un servidor nuevo, o en el de otro con el
  prefijo `contaperu_`.

- **B10, los perfiles: qué publica el servidor abierto y qué solo un integrador.** Cada operación de la tabla dice
  su `perfil` —`publico` o `integrador`— y una de integrador escribe por qué en `por_que_integrador`: sin ese motivo
  no carga. Las dos puertas filtran con la misma tabla (`contaperu-mcp --perfil`, `contaperu-http --perfil`,
  `crear_servidor(perfil=…)` y `crear_app(perfil=…)`), y lo de un integrador no aparece en el servidor público por
  ninguna de las dos. **Hoy las 18 son públicas**, así que el servidor abierto no cambia: lo que llegue con
  credenciales nace de integrador.
- **Los grupos y las perillas.** Cada herramienta del motor tiene su `grupo`, que sigue el camino de un mes: `leer`,
  `validar`, `asentar`, `informes`, `tesoreria`, `pcge` y `catalogos`. `contaperu-mcp` arranca con lo que se elija
  (`--grupo`, `--herramienta`, `--solo-lectura`, `--perfil`), y sin ninguna perilla sirve lo de siempre.
- **Un título por herramienta** (`api.textos.TITULOS`): «Leer un XML de SUNAT», «Diagnosticar un mes»… Es lo que el
  cliente enseña en pantalla en vez del nombre, y va en el `title` de la herramienta y en el de sus anotaciones. No
  pesa en el contexto. **Es lo único que cambió de lo que publica el servidor**: `publicado.json` se regeneró a
  propósito, y su diff son los 18 títulos en sus dos sitios.
- **Los límites de un número, y la sigla de CONCAR con su patrón.** `Campo` gana `minimo` y `maximo`, los dos
  incluidos, que `describir` publica y `validar` hace cumplir. La tasa de cada detracción (`detraccion_tasas`) los
  declara: de 0 a 100. Y la sigla de cada tipo en CONCAR declara el patrón de su T.G. 06 —una o dos letras o números en
  mayúsculas, o vacía, que es «sin sigla»—, el mismo que ya tenían la de la detracción y la del banco; en el núcleo y
  en STARSOFT no se pone, porque STARSOFT no tiene un largo documentado y su propia prueba escribe un «GRT». Son dos
  reglas que una aplicación escribía en su pantalla, y la que lo hacía las tenía dos veces sin que coincidieran en si
  el 0 valía: ahora las lee de `describir_configuracion`.

### Cambia

- **El servidor de `contaperu-mcp` es `crear_servidor()`**, una aplicación de la base como lo sería la de un
  integrador, y lo que había en `servidor_mcp` —los adjuntos, el «problem details», los tipos de los parámetros y el
  arranque— vive en `agentes.servidor`. Los nueve nombres de su `__all__` siguen importándose, y **lo que publica no
  se movió ni un byte**. Una diferencia para quien llame a `call_tool` desde Python: lo que el SDK rechaza antes de
  llegar al motor —un argumento obligatorio que falta— ya no es una excepción sino un `is_error`, que es lo que
  siempre vio un cliente por el protocolo.
- **El servidor MCP sobre el SDK v2.** Se presenta con su versión desde el constructor, y no escribiéndola en un
  atributo privado después de crearlo, que era lo único que la 1.x permitía. Las opciones de HTTP —sin sesiones y con
  la defensa del `Host`— van en la llamada que lo arranca. Atiende a los clientes 2025 y a los 2026-07-28 desde el
  mismo endpoint, y una herramienta pesada (`exportar`) corre en un hilo y no bloquea a las demás.
  **Lo que publica no se movió ni un byte**: `publicado.json` pasó sin regenerarse.

**La foto de lo que publica el servidor MCP, completa antes de migrar.** `tests/fixtures/mcp/publicado.json`
congelaba las herramientas y los recursos, pero no tres cosas que un cambio de SDK puede mover sin que se vea:

- **cómo se presenta el servidor**: su nombre, sus instrucciones y que su versión sea la de contaperu y no la del SDK.
  Se le pregunta por el protocolo, con un cliente en memoria, y no a los atributos del objeto;
- **el orden** en que publica herramientas y recursos, porque `tools/list` es una lista y un cliente la enseña así;
- **el título y el esquema de salida** de cada herramienta, y el título de cada recurso. Hoy son todos nulos.

Se amplió con el SDK 1.30 y ningún valor de los que ya estaban cambió. Es la vara de la migración, que tiene que
pasar sin mover un byte, igual que en la 6.2.0. Y lo que `INTEGRAR.md` enseña a importar de la puerta —los nueve
nombres de `servidor_mcp.__all__`— queda fijado por su propio test, porque la base va a vaciar ese módulo en
reexportaciones.

## [15.16.0] — 2026-11-21

### Un comprobante se nombra de una sola forma, y lo que alguien escribe se lee de vuelta

Había tres nombres para un comprobante: `api.serie_y_numero` («F001-123»), `pipeline.seleccion.etiqueta` («01
F001-123») y el `serie_numero_de` de cada driver. El segundo no se publicaba porque «no decide nada, da formato a un
nombre», y su resultado salía igual en `api.errores_de()[i]["comprobante"]`: era un contrato sin nombre, y la
aplicación en producción lo copiaba byte a byte y armaba a mano los nombres que aceptan sus lotes.

- **`api.nombre_del_comprobante(comprobante, *, con_contraparte=False)`**, nombre público nuevo: «01 F001-123», y
  con `con_contraparte=True` el documento de la contraparte delante, «20602222226 01 F001-123». Es **byte a byte**
  el de `errores_de`, que ahora lo llama: la serie y el número van como vienen en el documento. Acepta un
  `Comprobante` o un diccionario con `tipo_cp`, `serie`, `numero` y `contraparte_doc` —una fila de un ERP—, sin
  inventar el tipo que no venga.
- **`api.leer_nombre_del_comprobante(texto)`**, su inversa: lee «F001-0123», «01 F001-123», «20602222226
  F001-123» o «20602222226 01 F001-0123» y devuelve `{"tipo_cp", "serie", "numero", "contraparte_doc"}` normalizados
  como la clave del motor —el tipo con sus dos dígitos, la serie en mayúsculas, el número sin ceros delante y el
  documento solo con sus dígitos—, con `""` en lo que el nombre no dijo. Lo normaliza el propio `Comprobante`, así
  que no hay una segunda copia de `clave_de`.
- **Lo que no entiende lo rechaza** con un `ValueError` que dice qué, en vez de adivinar: un nombre sin guion («123»
  casaría con cualquier comprobante numerado así), uno con dos guiones, una sigla de un sistema contable («FT») en
  vez del tipo de la Tabla 10, o más de tres partes. No deduce el tipo de la serie: la E001 la llevan el recibo por
  honorarios y la factura emitida desde SOL.
- **`etiqueta` sigue siendo interna**, y por un motivo que ya no es el de antes: en el motor «etiqueta» es también la
  de un sub-diario, y la respuesta pública llama a este dato `comprobante`. Ahora llama a la función pública.
- **`asiento.serie_numero_de` se queda como está**, porque no es un nombre para una persona: es la serie-número tal
  como la escribe la línea de cada destino, con o sin ceros según sus opciones.

**Para quien integra:** un documento sin serie se nombra por su número («14 12345679») y ese nombre no se puede leer
de vuelta: se pide por su `id_externo`.

### El rechazo dice cuáles comprobantes

`api.problema()` copiaba `errores` y nada más, así que por HTTP y por MCP un `SinCentro` llegaba como «3
comprobante(s) sin centro de costo» sin decir cuáles, aunque la excepción los llevaba en `comprobantes`.

- **El problema lleva `comprobantes`** cuando el motor se negó por unos concretos —sin cuenta, sin centro, sin
  clase, un reparto, la detracción, lo que no cabe en el formato—: cada uno con su `comprobante` (el nombre de
  arriba), sus `partes` (las de `leer_nombre_del_comprobante`) y su `id_externo`, que es la llave de quien lo mandó.
  Cuando lo que falta es un código —una sigla, una moneda— la lista no viene: no es cosa de un comprobante.
- **`api/esquemas/problema.schema.json` se abre solo para ese miembro**: sigue con `additionalProperties: false` y
  la forma de cada comprobante también es cerrada.

### El catálogo de observaciones

- **`api.catalogo_de_observaciones()`**, nombre público nuevo, en `GET /v1/catalogos/observaciones` y en el recurso
  `contaperu://catalogos/observaciones`: los **59** códigos que `tributos/validar.py` puede dejar en un comprobante,
  cada uno con su `nivel` (`error` o `aviso`), su `pedir_a` (`contador` o `sistema`), su `texto` —lo que significa
  para cualquier comprobante; el mensaje de cada observación sigue llevando sus datos— y `nivel_por_origen`, donde el
  nivel cambia según de dónde salió el comprobante: `IGV_NO_CUADRA` y `TOTAL_NO_CUADRA` avisan en vez de bloquear si
  vienen de la propuesta del SIRE.
- **La tabla vive en `tributos/observaciones.py`, y `PEDIR_A` sale de ella** en vez de escribir los códigos a mano:
  queda igual clave a clave. Las reglas no se movieron; un test lee las llamadas de `validar.py` y se pone en rojo si
  un código se emite sin estar en el catálogo, si está y nadie lo emite o si su nivel no es el de su llamada, y
  valida un comprobante de cada origen para los dos cuyo nivel es una variable.
- **Es lo que se adelanta del hito J2**, lo que no depende de un país: la forma de cada entrada,
  `comprobantes.CodigoDeObservacion`, vive fuera de `tributos`. Partir la tabla en reglas universales y peruanas, con
  la fuente de cada una, sigue esperando a otra jurisdicción (`HOJA-DE-RUTA.md`).

### Cada driver dice cómo se le llama en pantalla

- **`NOMBRE_DE_PANTALLA`**, opcional en el contrato de un driver, y **`contrato.nombre_de_pantalla(modulo)`**, que lo
  lee: «CONCAR», «CONTASIS», «STARSOFT», «SIRE», «SIRE · No domiciliados», «PLE · Libro Diario», «PLE · Plan de
  cuentas», «CSV» y «open-accounting». Los nueve de serie lo declaran.
- **`drivers_disponibles()` lo sirve** en `nombre_de_pantalla`, y su esquema lo pide. Un driver de terceros que no lo
  declara cumple el contrato y sale con su `NOMBRE`; uno que lo declara vacío, o que no es un texto, no lo cumple.

Ninguna firma pública cambió: la superficie congelada solo crece (`nombre_del_comprobante`,
`leer_nombre_del_comprobante`, `catalogo_de_observaciones`, `contrato.nombre_de_pantalla` y `NOMBRE_DE_PANTALLA` en
cada driver congelado), y los snapshots de CONCAR y CONTASIS no se movieron. El MCP gana un recurso (son catorce).

**Para quien integra:** dos respuestas llevan una clave nueva —`comprobantes` en un rechazo y `nombre_de_pantalla` en
`drivers_disponibles`—, que es lo que la 15.x permite. Si validas esas respuestas contra el `problema.schema.json` o
el `drivers.schema.json` de una versión anterior, que son cerrados, la clave nueva no cabe: toma los de esta versión
(o el contrato OpenConta que la acompaña).

## [15.15.0] — 2026-11-21

### Las reglas para modelos, con nombre y ámbito, y todas dentro de lo que lee Claude Code

`api.REGLAS` era un solo texto y quien llama al motor de otra forma no se la podía traer: habla de `imputacion`,
`claves_previas` y `catalogos_sunat`, que en su conector no existen. Y el servidor MCP del motor publicaba unas
instrucciones de 3 832 caracteres con las reglas detrás del camino de sus herramientas, empezando en el 831, cuando
Claude Code solo lee los primeros 2 048 (medido el 21-nov-2026): la regla del no domiciliado le llegaba cortada y las
cinco siguientes no le llegaban.

- **`api.REGLAS_POR_CLAVE`**, nombre público nuevo: `{"documento": {clave: texto}, "llamada": {clave: texto}}`.
  - Las del **documento** valen para cualquiera que arme uno: `importes_en_positivo`, `tabla_10`, `dos_retenciones`,
    `detraccion`, `no_domiciliado`, `plan_de_cuentas`, `cuenta_no_se_inventa` y `lo_que_pone_el_sistema`. No nombran
    ningún argumento, operación ni destino del motor, y un test lo vigila descontando los campos del estándar.
  - Las de la **llamada** son de quien llama a estas operaciones: `configuracion`, `imputacion`, `claves_previas` y
    `falla_y_dice_por_que`, que era el párrafo de cierre.
  - Se importa `from contaperu.api import REGLAS_POR_CLAVE`; las del documento, `REGLAS_POR_CLAVE["documento"]`.
- **`REGLAS` sigue existiendo y es la unión**, con el encabezado de siempre y una viñeta por regla, en ese orden.
- **Cambia lo que dicen**, y quien se traía `REGLAS` lo nota:
  - se reescribieron más cortas, sin la historia de cada una, para que quepan;
  - entra la de la detracción: va por su código del Catálogo 54 contrastado con la tabla del contribuyente, y no se
    deduce del porcentaje del PDF, que comparten varios códigos —solo lo decían las descripciones de las herramientas—;
  - la lista de secciones de la configuración pasa de tres a seis (faltaban `starsoft`, `ple` y `ple_plan`) y deja de
    escribirse a mano: sale del contrato de cada driver de serie;
  - de dónde salen los códigos del no domiciliado y el convenio de cada país se mudó al `CAMINO`, porque nombra un
    recurso de este servidor.
- **Las instrucciones del MCP ponen las reglas antes del camino** y miden 2 793 caracteres: las reglas van del 176 al
  2 028. `PRESENTACION` quedó en una línea. Lo vigila `RECORTE_DEL_CLIENTE` en `tests/test_servidor_mcp.py`, contando
  en unidades UTF-16 como un cliente en JavaScript, y es un trinquete: una regla nueva paga su sitio acortando otra.

**Para quien integra:** el encabezado «Reglas que conviene tener claras» y las frases «SIEMPRE en positivo», «Tabla 10
de SUNAT», «NO es una detracción» y «plan de cuentas y sus sub-diarios» se conservan, así que partir el texto por ahí
sigue funcionando; pero si te traías el texto entero para un servidor tuyo, lo correcto es traerte las del documento
por su clave (`INTEGRAR.md`, «Tu propio MCP con el del motor debajo»).

### El MCP describe sus 52 parámetros

Las 18 herramientas publicaban cada parámetro con un nombre y un tipo, y nada más, mientras la puerta HTTP los
describía desde `api/tabla.PARAMETROS`. Ahora el MCP los publica desde ahí: la `description` de los 52, y el `enum` y
el `format` que la tabla declara, dentro de la rama del texto para que un opcional siga admitiendo `null`.

- **`driver` lleva su `enum`**, contado al arrancar desde `drivers_disponibles`, que suma los drivers de terceros que
  haya instalados. Por eso no está en la tabla: el contrato OpenConta es un archivo publicado y no puede saberlos. Es
  esquema y no validación: un destino que no existe lo sigue rechazando el motor con su `clave`.
- **`agrupar_por` lleva el suyo**, que la tabla ya tenía. Son los dos únicos cerrados, y un test lo fija: los catálogos
  de SUNAT siguen abiertos, para que un código nuevo llegue al motor y lo juzgue él.
- No se llevan los `$ref` de la tabla: apuntan a URLs que un cliente MCP no sale a buscar.

### Los textos del MCP que envejecieron

- `exportar` presenta `sire_no_domiciliados`, y deja de decir que solo `concar` y `csv` arman asiento: lo comprueban
  todos los de asiento, y cuáles son de registro lo dice su `familia`. Un test lo ata a los drivers que hay.
- `configuracion_por_defecto` nombra las seis secciones, derivadas como en la regla.
- `revisar_tesoreria` decía que ningún sistema legacy llevaba el libro de tesorería, y la 15.14.0 lo llevó a CONCAR.
- `drivers_disponibles` nombra `sire_no_domiciliados` entre los de `sunat`.

## [15.14.0] — 2026-11-21

### CONCAR lleva el libro de tesorería, calcado del pago que un CONCAR real aceptó

Hasta la 15.13 un libro de tesorería solo salía por el driver neutral: con un vocabulario legacy se paraba en
`LibroQueTodaviaNoSeNumera`, esperando el archivo real que dijera cuál era el sub-diario de bancos. Llegó: un pago a
proveedores que CONCAR aceptó (sub-diario de bancos, pago del 03-nov-2026; el archivo vive fuera del repositorio), y lo
que se midió en él, columna a columna, es lo que este driver escribe.

- **CONCAR declara el libro `tesoreria`** (`FORMATOS`). Cada línea con lo de una de compras —sub-diario, número,
  fechas, moneda `MN`, conversión `V` y marca `S`, importes en O y Q— y cuatro cosas propias, medidas en el pago:
  - **la glosa principal (F) es la de la LÍNEA**: cada 42 lleva la de su factura y la del banco «PAGOS VARIOS»;
  - **la línea cuyo documento es el vóucher** —la del banco, la del ITF— lleva la sigla de tesorería en R: `TL` por
    defecto, configurable en la sección `concar` como `tesoreria_tipo_doc`, hermana de `detraccion_tipo_doc`;
  - **la línea del efectivo se anexa a sí misma** (L = su 104), que es como la lleva CONCAR;
  - **el vencimiento (U) cae a la fecha del documento** cuando no hay: un vóucher no vence, y el pago lo lleva igual.
- **Se numera por el sub-diario de CADA cuenta bancaria** (John, 21-nov-2026: «en cada cuenta bancaria»), el que el
  usuario declara en su maestro (`CuentaBancaria.sub_diario`, 15.13.0): el número es el de las compras, mes más cuatro
  dígitos, uno por movimiento y empezando por lo que digan los `correlativos` de cada sub-diario —el 1 si no lo dicen—.
  El resumen de la exportación lleva el rango de cada sub-diario con el nombre de su banco («BCP PEN»).
- **Una cuenta sin sub-diario para el libro**: `asiento.CuentaBancariaSinSubDiario`, clave
  `cuenta_bancaria_sin_sub_diario`, nombrando las cuentas. `diagnosticar` la dice antes, a quien se la pide: el
  contador, en su maestro. `LibroQueTodaviaNoSeNumera` ya no se lanza; se conserva por la superficie congelada, y su
  clave sigue en lo que `diagnosticar` publica, siempre vacía.
- `exportar`, `exportar_archivo` y `generar_asiento` pasan los `correlativos` también a un libro de tesorería.

**Para quien integra:** si exportas tesorería a CONCAR, declara el `sub_diario` de cada cuenta bancaria y pasa los
`correlativos` de esos sub-diarios, como en compras. Con el driver neutral no cambia nada.

## [15.13.1] — 2026-11-21

### `por_pagar` recibe el sistema de la compra: en STARSOFT la cuenta del proveedor es la 42120001

Medido al integrarlo en la aplicación, antes de que nadie lo usara: `por_pagar` preparaba el documento con la
configuración **general**, así que daba la 421201 para todos. Pero cada sistema tiene su cuenta por pagar en su sección
—STARSOFT la 42120001 en soles y la 42120002 en dólares—, y un pago que nombra otra cuenta que la de su provisión no la
cancela. Pasarle la configuración ya aplicada tampoco servía: el motor la rechaza, porque lleva en la raíz claves que son
de una sección.

- **`api.por_pagar(…, driver=…)`**, opcional y al final de la firma, también por HTTP y por el MCP: el sistema donde se
  asentó la compra, el mismo que se le pasa a `exportar`. Vacío, lo general, que es lo que hacía la 15.13.0.
- El vigilante compara ahora `por_pagar` con el asiento real de la compra **en cada sistema** —el CSV, STARSOFT y el
  asiento neutral—, y cae si se le quita el `driver` a la preparación.

**Para quien integra:** si llevas la contabilidad en un sistema con su propia sección de cuentas, pasa su `driver`.

## [15.13.0] — 2026-11-21

### Pagar compras: cada línea 42 lleva la factura que cancela, y `api.por_pagar` dice cuánto (open-accounting 4.2)

Pagarle a un proveedor es revertir su 42 contra el banco, y el motor lo asienta desde la 12.9. Le faltaban dos cosas,
medidas en un pago real que un CONCAR aceptó (sub-diario de bancos; el archivo vive fuera del repositorio):

- **Una 42 se lleva por documento.** En aquel pago cada línea del proveedor lleva SU factura —tipo, serie-número,
  emisión y vencimiento—, una por documento y nunca agrupada por proveedor, y solo la del banco lleva el vóucher. El
  motor ponía el vóucher en todas, y una 42 sin su factura no la cancela en la cuenta corriente del proveedor.
- **Cuánto se le debe a cada uno lo ponía quien llamaba**, rehaciendo la regla del asiento de la compra. Con una cifra
  distinta, el pago no cancela lo que la compra provisionó.

Lo que entra:

- **`open-accounting` 4.2** ([enmienda 0035](estandar/enmiendas/0035-el-comprobante-de-una-parte-del-reparto.md)): una
  parte del `reparto` de un movimiento admite `comprobante`, `{tipo_cp, serie, numero, contraparte_doc, fecha_emision,
  fecha_vencimiento}`, con `tipo_cp` y `numero` obligatorios. Es aditivo: un documento 4.1 vale igual. Se valida en la
  puerta (`tesoreria.ImputacionInvalida`): una clave que sobra, un número que falta, una fecha que no lo es o un
  `contraparte_doc` que contradice el de la parte.
- **La línea de esa parte lleva el documento de su factura**, escrito como la línea de su compra —el número sin ceros a
  la izquierda según el destino, y el vencimiento que cae a la emisión—; su tercero cae al del comprobante si la parte
  no trae el suyo. La línea del banco sigue con el vóucher (0032), y una parte sin `comprobante` también.
- **`api.por_pagar(documento, configuracion=…, imputacion=…)`**, también por HTTP (`POST /v1/por_pagar`) y por el MCP
  (`por_pagar`): de cada compra, la cuenta del proveedor y lo que la compra le dejó en ella —el total menos la retención
  de 4ta y la detracción; en negativo una nota de crédito—, con la moneda, las fechas y la glosa. **Sale de la misma
  regla que el asiento**: `asiento.retenido_y_detraido`, extraída de `lineas_del_comprobante`, y `asiento.cuenta_tercero`.
  Prepara el documento como para asentar pero **no se para** por lo que bloquearía el asiento de la compra; las excluidas
  y las duplicadas no salen. Solo compras. Es lo que dice el documento, no lo pendiente: eso es `estado_de_cuenta`.
- **`CuentaBancaria.sub_diario`**, y su campo en `cuentas_bancarias` de la configuración: el sub-diario con que el
  sistema de destino asienta lo de esa cuenta (en CONCAR cada banco tiene el suyo). **Sin valor de fábrica**: lo pone
  el usuario. Todavía no lo usa ningún driver; lo usará el de CONCAR cuando escriba el libro de bancos (D6c).

**Para quien integra:** nada cambia si no usas lo nuevo. `validar_cuentas_bancarias` devuelve además `sub_diario` en cada
cuenta, vacío si no lo declaras. Los `$ref` al estándar citan el tag `open-accounting-4.2`.

## [15.12.0] — 2026-11-21

### La fila del SIRE en dólares que llega sin tipo de cambio toma el del día, si quien llama lo da

Medido el 21-nov-2026 en un RUC real: **SUNAT entrega filas en otra moneda con el tipo de cambio en blanco**. En la
propuesta de compras de un mes, una de sus 71 filas en dólares; en su exportación de **excluidos**, todas: 65 de 65,
133 de 133, 160 de 160 y 216 de 216, en cinco meses distintos. El importe viene **en soles**, como en la propuesta: se
comparó con la misma factura en la propuesta de otro mes, que sí traía su tipo de cambio, y en 57 de 58 el total es el
mismo número. Como desde la 15.9.0 el lector devuelve esos importes a la moneda del comprobante dividiéndolos por el
tipo de cambio de la fila, **una sola fila así tumbaba el archivo entero**: los excluidos de esos cinco meses no se
pudieron leer nunca, y tampoco aquella propuesta.

El motor no sale a la red, así que el tipo de cambio de cada día lo pone quien llama:

- **`sire_txt.parsear(…, tipos_de_cambio=…)` y `archivos.convertir_xml(…, tipos_de_cambio=…)`**, opcionales: un mapa
  fecha → tipo de cambio (`sire_txt.TiposDeCambio`). Lo esperado es el que SUNAT publica para cada día, que es el del
  Reglamento del IGV (art. 5, num. 17) y contra el que el SIRE valida.
- **Una fila en otra moneda sin tipo de cambio toma el de su fecha de emisión**, sus importes vuelven a la moneda del
  comprobante con él y **queda escrito en el comprobante**. La fila cruda sigue en `datos_originales["sire"]`, con su
  columna en blanco: el que usó el emisor pudo ser otro.
- **La fila que trae el suyo se divide por el suyo**, diga lo que diga el mapa.
- **Sin mapa, la fila falla como hasta la 15.11**. Con un mapa que no tiene ese día —o lo tiene en cero—, falla también,
  y el motivo dice qué día faltaba: no se adivina.
- Vale para los tres registros que lee este módulo —ventas, compras y no domiciliados— y dentro del ZIP.

**Para quien integra:** nada cambia si no pasas el mapa. Si lo pasas, un archivo que antes fallaba por una fila en
dólares sin tipo de cambio se lee entero.

## [15.11.0] — 2026-11-20

### La propuesta del SIRE sin comprobantes se lee como cero, y no como un libro desconocido

Medido el 20-nov-2026 en la propuesta de ventas de un mes que llevaba cuatro días: SUNAT todavía no tenía nada del
periodo y entregó **su cabecera de 40 columnas, ninguna fila y dos BOM delante** (`EF BB BF EF BB BF`). Las que traen
filas llevan uno solo: se comprobó con la de ese mismo mes dos semanas después y con la del mes anterior.

El lector tropezaba dos veces:

- **`utf-8-sig` quita un BOM, no dos.** El segundo se quedaba pegado a la primera columna (`"\ufeffRuc"`, que `strip()`
  no quita porque para Python no es un espacio), la cabecera dejaba de reconocerse y el archivo, cuyo nombre dice
  `140400`, salía en `no_leidos` como «un registro con una forma que este lector no conoce». La aplicación no tenía forma
  de distinguir eso de un cambio de formato de SUNAT, y lo enseñaba como un error.
- **Con un solo BOM tampoco entraba**: la cabecera sin filas fallaba con «El archivo del SIRE no tiene ninguna fila».

Lo que cambia:

- **Se quitan todos los BOM del principio** de cualquier TXT de SUNAT que lea este módulo, traiga filas o no.
- **Un registro de compras o de ventas con su cabecera y ninguna fila devuelve cero comprobantes**, sin error y sin nada en
  `no_leidos`. Sin cabecera sigue fallando como antes: lo vacío de verdad no dice qué es.
- **Sin filas, de quién es lo dice el nombre**, cuando es el de un libro electrónico: el RUC (`[2:13]`) y si es el
  registro de ventas (`140400`) o el de compras (`080400`). Uno de otro RUC o del otro libro falla con su motivo, como
  fallaría su primera fila. **El periodo no se comprueba**, porque el AAAAMM del nombre no siempre lo es: lo declarado
  de mayo de 2026, bajado con `registro_pedir` en noviembre, se llama `LE` + RUC + `202611`.

**Para quien integra:** un cambio de comportamiento. `parsear` devuelve `[]` donde antes lanzaba `SireInvalido`, y
`convertir_xml` deja de poner ese archivo en `no_leidos`. Si tu aplicación trataba «ningún comprobante y algo en
`no_leidos`» como un error, una propuesta vacía de SUNAT deja de serlo.

## [15.10.0] — 2026-11-14

### El resumen de un libro suma lo retenido al no domiciliado

Hasta hoy el resumen sumaba base, IGV y total, y nada del bloque `no_domiciliado`. Pero lo que se retiene y se paga
por las facturas del exterior es justo lo que se declara en el PDT 617 y se paga con el 1662, y el cuadre entre las
tres cosas se hacía a mano. En un mes real ese cuadre encontró una diferencia de base que nadie había visto. Lo
retenido es una suma del libro, y sumar el libro es del motor.

- **`resumen` y `comprobantes.resumen.del_libro` devuelven `no_domiciliado`.** En soles, como lo lleva el bloque
  aunque la factura sea en dólares, trae:
  - la suma de `renta_neta`, `impuesto_retenido` e `igv_utilizacion`, con la nota de crédito del exterior (97)
    restando como en el resto del libro;
  - `comprobantes`, cuántos entraron en la suma;
  - `proveedores`, los documentos distintos, que es lo que el 617 llama «cantidad de registros»;
  - `sin_impuesto_retenido`, cuántos no traen el impuesto. Una suma con un hueco no puede leerse como el total, y lo
    declarado de SUNAT llega sin esa columna (15.9.1).

  Qué es del registro lo dice el tipo (91, 97, 98) y no el bloque: un 91 leído sin él cuenta y no suma. Sin ninguna
  factura del exterior, la clave vale `null`. Los grupos no la llevan.
- **El esquema de la salida lo declara** (`api/esquemas/resumen.schema.json`).
  - Una prueba nueva compara ya la salida con él, resolviendo los `$ref` en local.
  - Nada lo hacía, y la primera versión de este cambio pasaba la batería con el esquema rechazando la clave.
- **El resumen importa el catálogo de los tipos del registro de no domiciliados**, y queda a la vista en el
  acoplamiento con lo peruano (`tests/fixtures/capas/acoplamiento_pe.json`).

**Para quien integra:** una clave nueva en la salida, sin cambiar ninguna de las que había.

## [15.9.1] — 2026-11-14

### Lo declarado de no domiciliados puede llegar sin la columna del impuesto retenido

Medido el 14-nov-2026 en lo declarado de setiembre de un RUC real, bajado con `registro_pedir`: la cabecera del 080500
trae sus 45 columnas —los 35 campos del anexo y CLU1 a CLU10— y cada una de las diez filas trae **44**. Falta el campo
29, «Impto.»: hasta la tasa todo cuadra con el preliminar y con el TXT presentado del mismo mes, y desde ahí cada valor
está una columna a la izquierda; el importe del impuesto no está en ninguna parte de la fila. Leída por posición, el
convenio `01` de un proveedor llegaba al bloque como un impuesto retenido de 1.00, el tipo de renta como exoneración y
la modalidad como tipo de renta. Lo vio John en la pantalla: «RENTA dice 1 sol». En el TXT presentado los diez
impuestos suman 1,019.34, y la declaración de retenciones de ese mes pagó S/ 1,020.

- **Leer** (`comprobantes.sire_txt.bloque_de_la_fila`): una fila del 080500 de 44 columnas se lee con el hueco del
  impuesto puesto en su sitio, así que el bloque sale **sin `impuesto_retenido`** —la fila no lo dice y el motor no lo
  calcula— y con el convenio, la exoneración, el tipo de renta, la modalidad y el art. 76 en sus claves. La fila cruda
  sigue en `datos_originales["sire"]` como la dio SUNAT, y reconstruir el bloque con ella da lo mismo.
- Las otras tres formas medidas no cambian: la exportación con sus 45 columnas, el preliminar de 35 y la que se presenta,
  de 37.

**Para quien integra:** un bloque leído de lo declarado con una versión anterior puede tener un impuesto retenido que es
el código del convenio. Volver a leer la fila cruda con esta versión lo deja vacío.

## [15.9.0] — 2026-11-11

### Los importes en dólares del RVIE y del RCE vienen en soles

⚠️ **Cambio de comportamiento a propósito, en el lector y en el driver `sire`.** En los registros del SIRE los importes
van en la moneda en que se lleva la contabilidad —la tercera bandera del nombre, `1` = soles— aunque el comprobante sea
en dólares; la moneda y el tipo de cambio de la fila dicen de qué moneda era el papel. El motor lo sabía desde la 15.3.1,
pero solo en el registro de no domiciliados. Lo destapó una propuesta de ventas real el 11-nov-2026: una factura en
dólares salía con su importe en soles y la etiqueta «USD», y las compras en dólares leídas así le preguntaban a la
Consulta Integrada por un total que no existe.

- **Leer** (`comprobantes.sire_txt`): las filas de ventas y de compras en otra moneda vuelven a la del comprobante,
  dividiendo cada importe por el tipo de cambio de la fila y al céntimo —base, IGV, sus descuentos, exonerado, inafecto,
  ISC, IVAP, ICBPER, otros, lo no gravado y el total—, después de decidir con el signo de SUNAT qué es descuento y qué
  pareja de compras trae importe. Las mismas negativas que el no domiciliado: sin tipo de cambio la fila no se lee, y
  una contabilidad en dólares con un comprobante en otra moneda tampoco. La fila cruda sigue en
  `datos_originales["sire"]`, en soles. Dentro del ZIP, la bandera es la del TXT de dentro.
- **Escribir** (`drivers.sire.txt`): una fila en otra moneda sale en soles, cada importe por su tipo de cambio
  (`en_soles`), y **el total como la suma con signo de sus columnas**, como lo escribe SUNAT: convertirlo aparte puede
  dejarlo a un céntimo. Hasta la 15.8.0 salían los dólares tal cual, y el comprobante quedaba declarado dividido por su
  tipo de cambio. Un comprobante en dólares sin tipo de cambio —solo llega con `--incluir-errores`, porque `validar` lo
  para con `TC_FALTA`— sale como antes.
- **La ida y vuelta es exacta**: lo que entra en soles se lee en dólares y vuelve a salir igual, columna a columna,
  porque el tipo de cambio es mayor que uno. Las filas en soles no cambian ni un byte.
- `datos/sunat/sire_campos.json` lo anota en la moneda y en el total de los dos registros.

**Para quien integra:** lo que ya se importó del SIRE en dólares con una versión anterior tiene sus importes en soles.
Volver a leer la fila cruda con esta versión los da en su moneda.

## [15.8.0] — 2026-11-10

### El resumen de un periodo, medido y con su lector

Medido el 10-nov-2026 con un RUC real, en los dos libros, con un mes presentado y otro sin presentar (lo medido, con sus
cifras, en las notas de `resumen`, `inconsistencias_resumen`, `ticket_consultar` y `constancia` del catálogo).

- **`sunat.leer_resumen(datos, registro=…)`**: el TXT de `resumen` —una línea de rótulos, una fila por tipo de
  comprobante («01-Factura», con las notas de crédito en negativo) y una fila «TOTAL »— leído por sus rótulos. Devuelve
  `{filas, total}` con los importes en `Decimal` y las claves de `sunat.COLUMNAS_DEL_RESUMEN`: 13 en compras, 15 en
  ventas. Otra forma es un `SireInvalido`.
- **`resumen` pasa a `verificado` en los dos libros.** En el mes presentado contestan los tipos 1 a 5 de compras y el
  1, 4 y 5 de ventas; en el sin presentar, solo el 1. El 6 y el 7 dieron 1070.
- **El resumen de inconsistencias contesta en todos sus tipos**, con el mismo JSON.
- **`peticion` valida el tipo de resumen por libro** (`tipos_de_resumen_por_libro`): el 7 es solo de compras, y el
  resumen de inconsistencias de ventas va del 1 al 4.
- **La constancia de recepción no viene en los tickets**: ninguno de los 47 de un periodo presentado trae
  `nomConstanciaRecepcion`, se pidan con un origen o con el otro. El manual la nombra como el TXT de lo generado con
  `.pdf`, y así queda anotado, sin medir.

## [15.7.0] — 2026-11-09

### Deshacer el preliminar es PUT, como dicen los dos manuales

⚠️ **Cambio de comportamiento a propósito.** `preliminar_eliminar` decía POST y los dos manuales dicen **PUT**, sin
cuerpo (Compras v28 5.17 · Ventas v30 5.15). Y en ventas tenía la ruta de **otra** operación —«eliminar preliminar
REGISTRADO» (Ventas v30 5.36 · Compras v28 5.60), que pide un cuerpo con el id del registro—: la de deshacer un reemplazo
es `…/registroslibros/{periodo}/eliminarreemplazo`, con el `codLibro` en la consulta. Quien la armaba con el motor
hasta la 15.6 habría llamado a la operación equivocada. En compras, `indEliminar` es `1` (todo) o `2` (solo lo de no
domiciliados). Sigue sin medir: es una escritura.

### Quitar un no domiciliado del preliminar: el CAR y el cuerpo

- **`comprobantes.sire_txt.car_de(comprobante)`**: el CAR que SUNAT le puso a un comprobante del 080500 al cargarlo,
  sacado de la fila cruda (`datos_originales["sire"]`), donde viajaba sin que nadie lo pudiera nombrar. Solo de lo leído
  del registro de no domiciliados —en el otro registro esa columna es la razón social—, y solo con la forma medida.
- **El CAR son 27 letras y dígitos**, medido en el preliminar de setiembre de 2026: el manual dice «solo dato numérico
  de 27 dígitos» (error 1136) y se equivoca.
- **`sunat.cuerpo_para_quitar_no_domiciliados(comprobantes)`**: el cuerpo de `no_domiciliados_eliminar_comprobante`
  (`noDomiciliados[{codCar, codTipoCDP, numSerieCDP, numCDP}]`). Valida antes de armar —el CAR, el tipo (91, 97 o 98,
  `sunat.TIPOS_DEL_REGISTRO_NO_DOMICILIADOS`), la serie y el número— y lanza `sunat.CuerpoInvalido`: es una escritura
  sobre producción, y un CAR equivocado quitaría otro comprobante o ninguno.

### Menor

- El docstring de `contaperu.sunat` ya no cuenta las operaciones a mano («quince», cuando eran veinte).

## [15.6.1] — 2026-11-04

### El no domiciliado, en su sub-diario: el 19, con la sigla «91» de fábrica

⚠️ **Cambio de comportamiento a propósito.** Hasta la 15.6.0 un 91 salía en el Excel de CONCAR en el sub-diario de
compras (el 11), como una compra común, y sin sigla en la configuración se plantaba. Desde esta versión va a **su
propio sub-diario, el 19** —el molde del recibo por honorarios con su 15—, y trae **la sigla «91» de fábrica** (John,
04-nov-2026: «para el excel concar el subdiario 19»; «el 91 es un código interno para SUNAT, pero mayormente lo único
que se ve son facturas; hagamos por default el 91 para avanzar»). Las dos cosas son configuración: quien tenga otra
sigla u otro número los cambia en `tipos.91`. Lo que ya se exportó no se mueve.

- `tipos` gana `"91": {"sigla": "91", "sub_diario": "19"}` en la configuración del asiento y en la de CONCAR.
- **La 97 y la 98 van al sub-diario del 91** cuando no tienen uno propio (`clasificacion.sub_diario`): son las notas
  del mismo registro, y así se cambia un solo número. No traen sigla de fábrica, porque casi no se ven: si llega una,
  el Excel la pide, como siempre.
- `etiquetas_sub_diario` rotula el 19 «No domiciliados».
- `catalogos.TIPO_NO_DOMICILIADO`, el 91 con nombre.

### `sire_txt.bloque_de_la_fila`, pública

El bloque del no domiciliado de una fila del 080500 (se llamaba `_bloque_no_domiciliado`). Una aplicación que guardó la
fila cruda —`datos_originales["sire"]`, que viaja con cada comprobante leído de ese registro— reconstruye el bloque con
ella sin volver a pedirlo a SUNAT y sin copiar las posiciones de las columnas.

### Lo medido del preliminar de no domiciliados

`no_domiciliados_exportar_preliminar` (5.39) se midió el 04-nov-2026 con un RUC real y pasa a `verificado`. **El SIRE no
arma una propuesta de no domiciliados**: el preliminar es lo que el contribuyente carga después de pagar el 1662. En un
mes con facturas cargadas, el ticket trae un TXT con cabecera y filas de 35 campos que el motor lee tal cual, y da las
mismas facturas que lo declarado, campo a campo. En un mes sin ninguna, SUNAT contesta al pedir con el **1124**, «La
búsqueda realizada no devolvió registros», que entra en `errores.sin_datos`: es un vacío, no un fallo.

- **Un 0 de SUNAT en la exoneración, el art. 76 y el año de la DUA se lee como vacío**
  (`sire_txt.CERO_ES_VACIO`). El preliminar lo escribe donde lo declarado deja la casilla vacía, y ninguno de los tres
  es un código: leído tal cual, cada fila daba dos avisos falsos —`EXONERACION_DESCONOCIDA` y
  `EXONERACION_CON_IMPUESTO`— que lo declarado no da. Una exoneración que sí está en la Tabla 21 se sigue leyendo.
- El resumen del tipo 7 respondió 1070 en los dos meses, incluido el que tiene facturas: sigue sin `verificado`.

## [15.6.0] — 2026-11-04 · con `open-accounting` 4.1

### El catálogo del SIRE: el registro de no domiciliados y el resumen

Cuatro operaciones nuevas en `datos/sunat/sire_api.json`, **del manual y sin medir** —ninguna lleva `verificado`, y
`sunat.verificado` lo dice a quien automatiza—:

- **`no_domiciliados_exportar_preliminar`** (Compras v28 5.39): lo que SUNAT tiene en el preliminar de no
  domiciliados del mes. Una lectura con ticket, del proceso 96 del Anexo I, y con filtros opcionales por importe,
  fecha, proveedor, tipo, serie y número.
- **`no_domiciliados_cargar`** (5.5): subir el TXT del 080500 por TUS, con el proceso 56. **Es una escritura**, y es
  la única validación del registro que existe por API: SUNAT lo valida al procesar el ticket (procesos 67 y 79). Que
  una factura del exterior sea auténtica no lo dice ningún servicio.
- **`no_domiciliados_eliminar_comprobante`** (5.38): quitar comprobantes del preliminar, por su CAR. El único PUT del
  catálogo, y su nota apunta tres cosas del manual que no cuadran.
- **`resumen`** (Compras 5.35 · Ventas 5.20): el resumen de un periodo en uno de sus siete tipos
  (`tipos_de_resumen`); el 7 es el de no domiciliados. Devuelve el archivo sin ticket.

Y `preliminar_eliminar` dice ya qué hace su `indEliminar` en compras: el 1 borra todo el preliminar y el 2, solo lo de
no domiciliados. Las gradas quedan en trece lecturas, cuatro escrituras y dos declarativas.

### El driver `sire_no_domiciliados`: el TXT del 080500

**El motor escribe el registro de compras de no domiciliados del SIRE** (Anexo 9 de la RS 040-2022, §8.5), hermano del
driver `sire`: el mismo canal, `sunat`, y otro registro, así que otro archivo. Lleva **solo el 91, el 97 y el 98** —el
complemento exacto de lo que deja fuera el `sire`: entre los dos parten las compras del mes sin solaparse, y un test
lo ancla—; lo demás sale en el resumen como «fuera del destino».

- **La forma es la del registro real que SUNAT aceptó** en setiembre de 2026: 35 campos, el 36 vacío y palote, CRLF,
  el CAR vacío, DD/MM/AAAA, importes y tasa con dos decimales y el tipo de cambio con tres; el nombre,
  `LE` + RUC + periodo + `00080500001112.TXT`.
- **Los importes van en soles.** Los de valor y total, que el comprobante lleva en su moneda, se multiplican por su tipo
  de cambio —lo inverso del lector—; los del bloque `no_domiciliado` ya están en soles y se copian tal cual. Una nota
  del no domiciliado va en negativo, y la tasa, nunca: es un porcentaje.
- **La ida y vuelta con el registro real** (`tests/test_driver_sire_no_domiciliados.py`; se salta si el archivo, fuera
  de Git, no está): leído y vuelto a escribir, cada fila sale igual campo a campo. La única diferencia son los espacios
  dobles dentro de la razón social y del domicilio, que el modelo colapsa al leer: el mismo ruido conocido de la razón
  social del 080400.
- **No se escribe** un no domiciliado sin país —el campo 17 no puede ir vacío: `SinPaisDelNoDomiciliado`— ni uno en
  otra moneda sin su tipo de cambio, que saldría en dólares bajo el rótulo de soles.
- Lo que **no** está medido todavía es que SUNAT acepte un archivo escrito por este driver: eso es cargarlo (5.5), y
  es otro paso. Tampoco el salto de línea del final: el registro aceptado no lo lleva y este, como el `sire`, sí.

**`no_caben` se pregunta en toda forma de driver.** El contrato lo prometía «opcional en cualquier forma», pero el núcleo
solo lo consultaba a los que llevan cuentas —`diagnosticar` y la negativa con `NoCabe`—, porque ningún driver de
`linea` lo declaraba. El del 080500 es el primero, y desde ahora `diagnosticar` lo lista y la forma `linea` también se
niega antes de escribir un byte. A los drivers de serie no les cambia nada: los otros tres que lo declaran llevan
cuentas.

### Las reglas del no domiciliado

`validar` revisa el 91, sus notas y el bloque `no_domiciliado`, cada regla con su norma. **Dos errores y el resto
avisos**, y la proporción es la que se midió: el registro real que SUNAT aceptó en setiembre de 2026 trae filas con el
Perú como país del no domiciliado y una renta neta que no es la bruta menos la deducción, y si eso bloqueara, el motor
le negaría el mes a quien ya lo tiene declarado. Ese registro no da ni un error.

- Errores: **`NO_DOMICILIADO_EN_VENTAS`** —el 91, el 97 y el 98 solo van en compras (Tabla 11 de la RS 040-2022)— y
  **`NO_DOMICILIADO_CON_IGV`** —el 080500 no tiene columnas de base gravada ni de IGV, y escrito ese IGV se perdería—.
- Avisos: `NO_DOMICILIADO_NO_APLICA` (el bloque en otro tipo), un `*_DESCONOCIDO` por cada tabla —país, vinculación,
  convenio, tipo de renta, modalidad, exoneración—, `PAIS_PERU_NO_DOMICILIADO` (LIR art. 7), `RENTA_NETA_NO_CUADRA`
  (salvo las presunciones del art. 48), `IMPUESTO_RETENIDO_NO_CUADRA` (la neta por la tasa, art. 76),
  `CONVENIO_NO_ES_DEL_PAIS` (con el sugerido en el texto), `IGV_UTILIZACION_NO_CUADRA` (el 18 % de lo comprado en
  soles, Ley del IGV arts. 1 b), 13 y 17) y `EXONERACION_CON_IMPUESTO` (art. 19).
- **Un 91 sin el bloque no se observa**: los que entraron antes no lo traen, y lo que el 080500 exige lo pedirá su
  driver al exportar. ⚠️ Un 91 que sí lo trae puede pasar de «ok» a «observada» por un aviso: es un cambio de
  comportamiento a propósito.
- La tasa por tipo de renta todavía no se comprueba: exige citar los arts. 54 y 56 de la LIR código por código.

### El lector del 080500 rellena el bloque

Lo que hasta la 15.5 viajaba solo en la fila cruda entra al bloque `no_domiciliado` del comprobante: el país, el
domicilio, el beneficiario, la vinculación, la renta bruta, la deducción, la renta neta, la tasa, el impuesto retenido,
el IGV de utilización, el convenio, la exoneración, el tipo de renta, la modalidad, el art. 76 y el documento que
sustenta el crédito fiscal (`sire_txt.POS_DEL_BLOQUE_NO_DOMICILIADO`, cada índice anclado al rótulo de SUNAT). **Sus
importes se copian tal cual, en soles**, sin devolverlos a la moneda del comprobante como los de valor y total; en una
nota del no domiciliado, en positivo. Lo vacío de la fila no entra, y la fila cruda sigue viajando en
`datos_originales["sire"]`. El registro real de setiembre de 2026 entra entero, cada fila con su país y su tipo de
renta, y su documento valida contra el esquema 4.1.

### El estándar · `open-accounting` 4.1: el bloque del no domiciliado

**El comprobante gana `no_domiciliado`** (enmienda 0007, de `reservada` a `final`): lo que el registro de compras de no
domiciliados del SIRE —el 080500, Anexo 9 de la RS 040-2022— pide de una factura del exterior y que el resto del
comprobante no dice. Un objeto cerrado, o nulo, con el país y el domicilio; el beneficiario efectivo; la vinculación;
la renta bruta, la deducción, la renta neta, el porcentaje y el impuesto retenido; el IGV de la utilización del
servicio; el convenio, la exoneración, el tipo de renta, la modalidad y el art. 76; y el documento que sustenta el
crédito fiscal. Ninguna clave es obligatoria en el estándar: las exigirá el driver del 080500.

- ⚠️ **Sus importes van EN SOLES**, como los declara el registro, aunque la factura sea en dólares. Medido sobre un
  registro real: el impuesto retenido se calculó en soles y no vuelve igual si se convierte. Es la única excepción a
  «los importes van en la moneda del comprobante», y es del bloque.
- **La reserva preveía otra cosa** —un texto con el número del comprobante del exterior—, y se cambió antes de
  publicar: ese número ya vive en `serie` y `numero`.
- **No entra en ningún asiento**: el 91 se sigue asentando como compra común, y un test lo fija comparando el asiento
  con y sin el bloque. Sí llega a la cabecera que ve un driver y vuelve al documento tal cual.
- **Sube la menor, no la mayor**: un documento 4.0 es un 4.1 que no usa el bloque. Sube porque el tag
  `open-accounting-4.0` ya está publicado y no se mueve, y el LEEME del estándar deja de decir que el tag avanza.
- Entra la deuda que la 4.0 dejó escrita: la descripción de `tipo_nota` nombra las notas del no domiciliado, 97 y 98.
- Las instrucciones del agente dicen dónde va la renta retenida a un proveedor del exterior —en el bloque, no en
  `retencion_4ta`— y que sus importes van en soles.

### Los catálogos del registro de no domiciliados

El primer paso para darle forma al no domiciliado: los seis catálogos contra los que se leen las columnas del registro
080500 que hasta hoy viajaban crudas. Salen del **Anexo 01 de la RS 040-2022** —la norma del SIRE—, transcritos del PDF
de SUNAT, en `datos/sunat/catalogos.json` con su fuente, y en `contaperu.catalogos`:

- **`PAISES`** (Tabla 16, 273 códigos de cuatro dígitos; el 9589 es el Perú, `PAIS_PERU`). Siete nombres se
  corrigieron de cómo los deja el PDF: tres traen un «?» donde va una letra (ESPAÑA, ASCENCIÓN, CAMPIONE D'ITALIA) y
  cuatro salen con las palabras pegadas.
- **`VINCULOS_ECONOMICOS`** (Tabla 17, art. 24 del Reglamento de la LIR), **`CONVENIOS_DOBLE_IMPOSICION`** (Tabla 18),
  **`TIPOS_RENTA`** (Tabla 19, con el artículo de la LIR de cada renta), **`MODALIDADES_SERVICIO`** (Tabla 20) y
  **`EXONERACIONES_NO_DOMICILIADO`** (Tabla 21, art. 19 de la LIR).
- ⚠️ **Los números son los del SIRE.** El Anexo 3 de la RS 169-2015, el del PLE, numeraba las mismas tablas 35, 27, 25,
  31, 32 y 33. Por eso cada catálogo se nombra por lo que es y el número solo vive en su fuente.

Y **`convenio_sugerido(pais, fecha)`**: el convenio para evitar la doble imposición que le toca a un no domiciliado por
su país de residencia, en la fecha de emisión —Chile y Canadá desde 2004, la Decisión 578 de la CAN para Bolivia,
Colombia y Ecuador desde 2005, Brasil desde 2010, México, Corea, Suiza y Portugal desde 2015—, con su motivo. Es una
sugerencia: aplicarlo exige el certificado de residencia (D.S. 090-2008-EF). Japón tiene convenio desde 2022 y la Tabla
18 no le da código, así que devuelve vacío y no elige «09 Otros» por su cuenta; el Perú y un país que no existe, también
vacío. La tabla de qué país tiene convenio es del motor (`datos/sunat/convenios.json`, `CONVENIOS_POR_PAIS`), con su
fuente.

`api.catalogos_sunat()` los sirve todos, con su esquema; son claves nuevas y no obligatorias.

## [15.5.0] — 2026-11-01

### Los lectores de lo que SUNAT ve de un periodo

Lo que contestan dos operaciones del SIRE, leído, después de medirlas contra producción en un mes sin presentar y en
uno presentado. Están en `contaperu.sunat` (`sunat/respuestas.py`), reciben los bytes de la respuesta —o el ZIP que la
trae— y fallan con `SireInvalido` y su motivo ante una forma que no es la medida, nunca con una lista a medias.

- **`leer_inconsistencias(datos)`** → `{por_comprobante, del_archivo}`. Cada entrada de `por_comprobante` es
  `{clave, codigo, descripcion, semaforo, campo, monto}`: `clave` es la de `clave_de`, la misma con que una aplicación
  sabe si ya tiene el comprobante, y `monto` un `Decimal` con su signo. `del_archivo` son las que no nombran
  comprobante, como la cantidad o los montos totales del archivo distintos de la propuesta. Resuelve las tres cosas
  que se midieron: a las filas les falta «Tipo Doc. Emisor» y van corridas un lugar respecto de la cabecera; la
  cabecera cambia de un mes a otro, así que cada dato se busca por su rótulo; y cada fila puede venir dos veces.
- **`leer_casillas(datos)`** → `{numero_de_orden, ventas, compras}`, una fila por concepto del 621:
  `{casilla, concepto, registro, inconsistencias, propuesta, declarado, diferencia}`. Los importes, `Decimal` con su
  signo, y `None` donde la columna no aplica —vacío no es cero—. Las filas de desglose al 18 % y al 10 % van sin
  casilla, debajo de la suya.

Probados sobre archivos sintéticos con la forma medida, y contra los archivos reales de la medición antes de publicar:
1 941 inconsistencias distintas, como el conteo hecho a mano, y en las 53 filas de casillas la diferencia es la
propuesta menos lo declarado. Los excluidos y los no incluidos no necesitan lector propio —traen el formato de la
propuesta, que `comprobantes.sire_txt` ya lee— y el resumen de inconsistencias es un JSON que se usa tal cual.

### Lo medido de las casillas del 621

- **`casillas`, verificada.** El tipo de descarga es `txt` en letras, como el ejemplo del manual de compras: con los
  códigos 0, 1 y 2 de los dos anexos, SUNAT responde 204 sin cuerpo. La vista comparada de un mes presentado es un
  texto en dos bloques, ventas y compras, con siete columnas: el concepto, su casilla del 621, lo del contribuyente,
  las inconsistencias, la propuesta de SUNAT, lo declarado en la DDJJ y la diferencia. La preliminar de un mes ya
  generado responde 1070. El detalle, en la nota de la operación.

## [15.4.2] — 2026-11-01

### Lo medido sobre un mes presentado

La segunda medición fue sobre setiembre de 2026, un mes ya generado, con el mismo RUC real. Queda en las notas de
cada operación del catálogo.

- **`excluidos`, verificada.** Ticket en 06 y un TXT con el formato de la exportación de la propuesta, que
  `comprobantes.sire_txt` lee tal cual. En un mes presentado, los excluidos son lo que SUNAT tenía en la propuesta y
  no se declaró: incluyen todos los comprobantes con la inconsistencia 341, «no se encuentra en el archivo plano».
- **`inconsistencias_resumen`, verificada en los dos libros**: el GET respondió también en compras.
- **`inconsistencias_comprobante`**: la cabecera cambia de un mes a otro —la de un mes sin presentar empieza por
  «Archivo cargado», la de uno presentado no—, pero siempre trae un rótulo más que las filas, porque a las filas les
  falta «Tipo Doc. Emisor». Y en setiembre **cada fila venía dos veces**, idénticas. Siete códigos más, con su
  descripción y su semáforo.
- **`casillas`**: la preliminar respondió 1070, porque un mes generado ya no tiene preliminar, y la comparada con
  `0` respondió 200 con el cuerpo vacío. El tipo de descarga sigue por decidir; el Anexo III de compras, que la nota
  citaba sin leer, dice 0 txt, 1 csv y 2 excel.

## [15.4.1] — 2026-11-01

### Lo medido de las tres operaciones de la 15.4.0

Se llamaron contra producción el mismo día, con un mes sin presentar de un RUC real. Lo medido queda en el catálogo,
en una `_nota_medida` por operación, y lo que respondió se marca `verificado` en su libro.

- **`inconsistencias_comprobante`, verificada en compras.** El ticket termina en 06 con un ZIP de un TXT. **La
  cabecera trae 21 rótulos y las filas 20 campos**: falta «Tipo Doc. Emisor» y desde ahí la fila va corrida un lugar,
  así que un lector no puede fiarse de la cabecera. La fecha llega con hora, y cada fila lleva el código de la
  inconsistencia, su descripción, su monto y un semáforo (1 o 2). En ventas, el mismo mes respondió 1070.
- **`inconsistencias_resumen`, verificada en ventas.** El JSON del manual, con el periodo en `perPeriodoTributario` y
  `codTipoResumen` como texto.
- **`casillas`** respondió 1070 en las dos vistas y con los dos tipos de descarga: el mes no estaba declarado, y las
  casillas salen de lo declarado. El tipo de descarga queda por decidir sobre un mes presentado.
- **`excluidos`** dio ticket y el ticket se quedó en 01 los cuatro minutos que se le esperó.

### Corregido

- **El resumen de inconsistencias es GET en los dos libros.** El manual de compras lo documenta como POST, y la 15.4.0
  le creyó: medido, el POST respondió 405. `metodo_por_libro` se queda sin operación que lo use; el catálogo lo sigue
  admitiendo, con sus reglas.

### Añadido

- **`errores.sin_datos`, y `SireRechaza.sin_datos`.** El 1070 («No se ha encontrado información de comprobantes de
  pago en Periodo Seleccionado», medido) y el 1518 («No existen documentos para exportar», que estaba entre los
  frecuentes) no son un fallo de la petición: son SUNAT diciendo que no tiene nada de ese periodo. Quien lee lo que
  SUNAT ve de un mes los trata como una lista vacía. `contaperu.sunat.errores.SIN_DATOS` los lista.

## [15.4.0] — 2026-11-01

### Lo que SUNAT ve del periodo: tres operaciones del SIRE, del manual y sin medir

Una aplicación que integra el motor pidió leer lo que SUNAT ve de un periodo antes de generarlo —qué comprobante tiene
una inconsistencia— y las casillas con las que pre-llena el formulario 621. El catálogo de la API del SIRE suma tres
operaciones, todas de grada `lectura` y **sin `verificado`**: se escriben del manual y se miden antes de que nadie las
use donde importa, como se hizo con lo declarado.

- **`inconsistencias_comprobante`** (Compras 5.44 · Ventas 5.25). Pide el archivo de las inconsistencias por
  comprobante; devuelve un ticket, y su código de proceso es el 13 del Anexo I. En compras exige `codOrigenEnvio` y en
  ventas no. Hasta la 15.3 la declaraba fuera del motor la aplicación que la usaba: era la única de las que una
  integración necesitaba que el catálogo no tenía.
- **`inconsistencias_resumen`** (Compras 5.36 · Ventas 5.21). El porcentaje de comprobantes con inconsistencias,
  relacionadas o no con el crédito fiscal, en cantidad y en monto. Devuelve JSON.
- **`casillas`** (Compras 5.41 · Ventas 5.23). El reporte de las casillas del periodo, preliminar o comparada.
  **No lleva libro**: los dos manuales describen la misma URL. Devuelve el archivo sin ticket, y el tipo de descarga
  no está claro en los manuales (ventas: 0 txt, 1 xls, 2 pdf; compras escribe `txt` en su ejemplo).

### El método puede ir por libro

- **`metodo_por_libro`**, con las mismas reglas que los otros campos por libro: solo para libros con ruta, y cada
  libro con ruta tiene que tener el suyo. Lo pide el resumen de inconsistencias, que el manual de compras documenta
  como POST y el de ventas como GET. `peticion` devuelve el del libro.

### Corregido

- **Los códigos de proceso de `excluidos` (97) y `no_incluidos` (11)**, los del Anexo I de los dos manuales. No los
  declaraba el catálogo, y fuera del motor se usaba el 12, que el Anexo I llama «Generar archivo exportar preliminar».
  Al bajar el archivo de un ticket manda el que diga SUNAT al consultarlo, así que el error no había mordido.

## [15.3.2] — 2026-11-01

### Corregido

- **La 87, la nota de crédito especial, invierte el asiento como la 07** (John, 01-nov-2026: «Sí, que invierta»).
  Restaba en el `resumen` —es `NOTAS_CREDITO`— y se asentaba como una compra, así que el libro y el Excel decían
  cosas opuestas del mismo comprobante. La 15.3.0 la había dejado fuera a propósito, como pregunta abierta, y la
  Tabla 11 de la RS 040-2022 la pone en el registro de compras (8.4), como a la 07. Su hermana, la 88, se asienta como
  la 08.
- **Y las dos llevan el documento que modifican** (`TIPOS_NOTA`), que en el camino al Excel se perdía. Ahora
  `TIPOS_INVIERTEN` es exactamente `NOTAS_CREDITO` y `TIPOS_NOTA` exactamente `NOTAS`, y un test lo exige: lo que resta
  en el libro es lo que invierte en el asiento.

## [15.3.1] — 2026-11-01

### Corregido

- **Los importes del registro de no domiciliados vienen en la moneda de la CONTABILIDAD, no en la del comprobante.**
  La 15.3.0 los leyó como si fueran de la moneda del comprobante, y una suscripción de 20 dólares salió como 67.24
  «USD»: era 20 × 3.362, en soles. Lo dice la regla 5 del campo 16 del Anexo 9 de la RS 040-2022 —el tipo de cambio
  es «el utilizado para la conversión a soles en caso lleve su contabilidad en soles»— y lo dice el nombre del
  archivo, cuya tercera bandera es la moneda en que se lleva (1 soles, 2 dólares). Ahora `sire_txt` devuelve cada
  importe a la moneda del comprobante con el tipo de cambio de su fila, al céntimo: las diez filas del mes real dan lo
  que dice cada factura (9.99, 100.00, 18.82, 24.00, 20.00… y 201 885.23 dólares). Los soles se conservan en la fila
  cruda (`datos_originales["sire"]`), y el asiento los recompone con ese mismo tipo de cambio.
- **Lo que no se sabe convertir no se adivina**: un comprobante en otra moneda sin tipo de cambio, o uno que no está en
  dólares de quien lleva su contabilidad en dólares —que pasó por soles antes, y esa vuelta no se ha visto en un
  archivo real—, hacen fallar la lectura con su motivo. Sin la bandera en el nombre se entienden soles.

## [15.3.0] — 2026-11-01

### Se lee el registro de compras de no domiciliados

El ZIP de lo declarado de compras trae dos TXT, y de la 15.1 a la 15.2 el segundo —el registro de no domiciliados,
080500— se reconocía y se decía en `no_leidos` sin leerse: en el mes real con el que se midió eran diez compras fuera
de la tabla. **Ahora `comprobantes.sire_txt.parsear` lo lee**, con su mapa (`POS_NO_DOMICILIADO`, Anexo 9 de la RS
040-2022, §8.5), suelto o dentro del ZIP junto al otro registro, y en sus dos formas: la exportación de lo declarado
(cabecera, 35 columnas y CLU1 a CLU10) y la que se presenta (sin cabecera, 36 campos y palote), que se reconoce por
la forma de su fila —el periodo, el CAR y la fecha— o por el código de su nombre.

- **Se lee lo básico** (decisión de quien lo pidió): fecha, tipo, serie, número, el valor de las adquisiciones (a
  `valor_no_gravado`, porque el documento del exterior no lleva IGV), otros, total, moneda, tipo de cambio y el
  proveedor. **Su identificación va tal cual, con sus letras**, y con el tipo `0` del Catálogo 06: en el mes real
  había un código interno, un PAN de la India y un RUC peruano, y el registro no trae columna de tipo.
- **Lo demás viaja en la fila cruda** (`datos_originales["sire"]`): el país, el beneficiario, el IGV de utilización
  del campo 14, la renta bruta y neta, la tasa, el impuesto retenido y el convenio. Darles forma es la enmienda 0007
  (`no_domiciliado`), que sigue reservada hasta que haya un asiento que los use.
- **Las negativas de siempre**: otro RUC (aquí va en el nombre del archivo, porque la fila no lo trae), otro periodo o
  el libro de ventas fallan con su motivo. Y uno cuyo nombre dice 080500 sin ninguna de las dos formas va a
  `no_leidos`, como cualquier registro que SUNAT haya cambiado.
- **No está en `datos/sunat/sire_campos.json`**: ese mapa confronta lector y escritor, y este registro no tiene
  escritor. Su ancla es la cabecera de SUNAT, columna a columna, en una prueba.

### Fuera del TXT del SIRE, dentro del asiento

- **`catalogos.DEL_REGISTRO_DE_NO_DOMICILIADOS`** (91, 97 y 98, nuevo en la superficie pública): se anotan en su
  registro, el 080500, y el driver `sire` —que escribe el 080400— los deja fuera y los cuenta en `fuera_del_destino`,
  como al recibo por honorarios. `catalogos_sunat` lo publica en `del_registro_de_no_domiciliados`.
- **En el asiento, el 91 es una compra común**: el gasto contra el proveedor, sin ninguna línea de IGV, con la sigla
  que el entorno configure en `tipos` —sin ella se planta, como cualquier tipo sin sigla—. No contradice el descarte
  de `ARQUITECTURA.md` («asentar el 91 como costo»): lo descartado es asentar su IGV como costo, y aquí no se asienta
  ningún IGV porque el documento no lo lleva; el crédito vive en el 1662. El par autoliquidado y la renta retenida
  siguen siendo el hito C12.

### Corregido

- **La nota de crédito del no domiciliado es la 97, no la 87.** `NOTAS_CREDITO` decía «07 domiciliado · 87 no
  domiciliado» en sus dos copias, y el catálogo de este mismo motor llama a la 87 «nota de crédito especial». Ahora
  son `07 · 87 · 97` y `08 · 88 · 98`: la 97 resta en `resumen`, pide su referencia y tiene catálogo de motivos; en el
  asiento invierte como la 07, y las dos llevan su documento modificado (`TIPOS_INVIERTEN`, `TIPOS_NOTA`). Hasta hoy no
  había llegado ninguna; llegan con el registro que se empezó a leer en esta versión.
- **La 87 y la 88 no se tocaron en el asiento**, y queda dicho en `catalogos/comprobantes.py`: restan en el resumen
  pero no invierten ni llevan referencia. Es una pregunta abierta, porque «especial» puede querer decir justo eso.
- **Lo que NO se corrigió todavía: la descripción de `tipo_nota` en el esquema del estándar**, que sigue diciendo «de
  crédito (07, 87)». Es texto, no regla —el catálogo de motivos lo elige `motivos_de_nota`, que ya cubre la 97—, y
  cambiarlo obligaría a mover el tag `open-accounting-4.0`, que ya está publicado. Entra con la próxima versión del
  estándar.

## [15.2.1] — 2026-11-01

### Corregido

- **Lo declarado de ventas, medido.** La 15.2.0 lo trajo del manual (Ventas v29 5.27) sin `verificado`; se midió
  contra producción el mismo día, con setiembre de 2026 de un RUC real, y `verificado_por_libro` lo dice ahora para
  los dos libros. Lo medido: el `codProceso` 23 del ejemplo respondió a la primera; el ticket terminó en 06 con un ZIP
  de UN TXT —sin el registro de no domiciliados que acompaña a compras—, **sin cabecera, de 38 campos y palote**, en
  el orden de la exportación; y `comprobantes.sire_txt` lo leyó sin un cambio: 14 comprobantes, sin un error. Una
  prueba fija esa tercera forma de las mismas columnas.
- **`ticket_consultar` y `ticket_archivo` llevan `verificado`**: la misma medición pasó por las dos.

No cambia ninguna petición ni ninguna salida: cambia lo que el catálogo afirma, y ahora lo afirma con evidencia.

## [15.2.0] — 2026-11-01

### Lo declarado de ventas, del manual y sin medir

La 15.1 trajo lo declarado de compras, medido contra producción. El de ventas existe (Ventas v29 5.27, «descargar
RVIE por periodo») y **no se parece**: otra ruta, el periodo como `perTributario` en la consulta, el libro como
`codLibro`, sin `codMoneda` ni `lisPeriodos`, y el `codProceso` de su ejemplo es el 23, «Generar reporte Libro RVIE»
en el Anexo I. Entra escrito del manual y **sin verificar**, a propósito: en compras el manual se equivocó en dos
cosas que solo se vieron al medir. La medición es el paso siguiente.

### Añadido

- **`registro_pedir` en ventas**, con sus parámetros y su código de proceso.
- **Lo que difiere por libro se declara por libro**: `params_obligatorios_por_libro`, `cod_proceso_por_libro` y
  `verificado_por_libro`, que `peticion` lee cuando la operación los tiene. Lo que falta en uno no cae al valor
  general —dos libros que no piden lo mismo no comparten lo que a uno le falta— y el catálogo no arranca si uno de
  esos campos habla de un libro sin ruta.
- **`sunat.verificado(operacion, registro=…)`**: si esa operación se midió contra producción para ese libro, y
  cuándo. Es la pregunta de quien automatiza: lo declarado de compras sí, el de ventas todavía no.
- **`peticion` rellena `perTributario`** con el `periodo` cuando la operación lo exige y su ruta no lo lleva dentro.
  Es el mismo dato con el nombre de SUNAT, y solo pasa en lo declarado de ventas.

### Cambia

- **`registro_pedir` ya no tiene `verificado`, `params_obligatorios` ni `cod_proceso` de operación entera**: los tres
  pasan a su forma por libro, porque con ventas dentro un solo valor sería verdad en un libro y mentira en el otro.
  `peticion` devuelve lo mismo que antes para compras; quien leyera `operaciones()["registro_pedir"]["verificado"]`
  —la 15.1 salió hoy mismo y solo la usa una aplicación— pregunta ahora `sunat.verificado(…)`.

## [15.1.0] — 2026-11-01

### Lo declarado de un periodo, que no es la propuesta

**Lo que lo trajo.** Un estudio comparó la propuesta del SIRE de setiembre de 2026 con lo que ese mes había
declarado y no se parecían: la propuesta traía 3 040 compras. La propuesta es el **borrador** de SUNAT, sigue viva y
se actualiza a diario aunque el mes ya se haya generado; lo declarado es el registro que se **generó** en SOL, y se
pide por otro servicio. Se midió contra producción el 01-nov-2026, con un RUC real: lo generado tenía 1 326.

### Añadido

- **`registro_pedir`, la duodécima operación del SIRE** (Compras v28 5.51): baja lo declarado de un periodo. Es de
  lectura y devuelve un ticket, como `propuesta_pedir`, y su archivo se baja con `ticket_archivo`. Es la primera
  operación del catálogo con **`verificado`**, y lo medido está en su nota porque es más de lo que el manual
  sostiene: `codMoneda` es obligatorio aunque el manual no lo marque, y con `PEN` llegan también los de dólares; el
  manual describe `codProceso` con 00, 01 y 02 y su ejemplo manda **70**, que es el que respondió. Solo compras: el
  RVIE tiene su propia descarga y no se ha leído ni medido. `no_existe_por_api` sigue diciendo que **generar** el
  registro es de una persona en SOL; bajar lo generado ya no lo es.
- **`sunat.estado_de_periodo(codigo)`** y **`sunat.ESTADOS_DE_PERIODO`**: si un mes ya se generó, o sea, si hay algo
  declarado que bajar. El manual no dice los códigos de `periodos`; se midieron —01 y 02 «Presentado», 03 «No
  Presentado»— y viven en `estados_de_periodo` con su fuente, que el catálogo exige para arrancar. **Un código que no
  se conoce cuenta como no presentado**: lo seguro es seguir con la propuesta y no pedir un registro que quizá no
  existe. `periodos` también lleva `verificado`.
- **`no_leidos` en la lectura de archivos** (`ResultadoLectura.no_leidos` y `_lectura.no_leidos` en `leer_xml` y
  `leer_archivos`): los libros electrónicos de SUNAT que el motor no sabe leer, con `{archivo, codigo, filas,
  motivo}`. Lo declarado trae en el mismo ZIP el **registro de compras de no domiciliados** (código 080500), con su
  propio formato —el periodo delante, país, renta y retención detrás—, que el motor todavía no lee. Se reconoce por
  el código de su nombre o por su cabecera, y se comprobó contra los dos archivos reales: el que bajó
  `registro_pedir` y el que se presentó. La línea de comandos lo enseña debajo de los errores.

### Cambia

- **Un libro de SUNAT que no se sabe leer ya no se ignora en silencio.** Hasta la 15.0, un `.txt` sin la forma del
  SIRE caía con las hojas de estilo y los `.css` del facturador, como un acompañante, y sus filas se perdían sin un
  error: así se perdían las diez compras de no domiciliados del mes real, y así se perdería el registro entero el
  día que SUNAT le cambiara la forma —una tabla vacía donde había mil filas—. Ahora un `.txt` que se llama como un
  libro electrónico (`LE` + RUC…), o que trae la cabecera del de no domiciliados, va a `no_leidos` con sus filas
  contadas. **No va a `errores`**, a propósito: el registro de al lado se leyó bien, y quien pare ante cualquier
  error dejaría de enseñar lo declarado entero. Un `.txt` cualquiera —unas notas, un léeme— se sigue ignorando como
  siempre, y ningún archivo de salida cambió: los dos snapshots quedaron intactos.
- **Dentro de un ZIP, `sire_txt` lee el TXT que tiene la forma del SIRE**, no el primero de la lista. Lo declarado
  trae dos, y en el real el registro iba primero por suerte.
- **`peticion` rellena dos parámetros más, y los dos los respalda el catálogo**: `codOrigen`, que es el
  `codOrigenEnvio` de las demás con el nombre que le da la 5.51, y `codProceso` **solo** donde la operación lo exige y
  declara el suyo. En `ticket_archivo` sigue poniéndolo quien recuerda de qué operación venía el ticket, y lo que
  llega nunca se pisa.

### Lo que NO cambia

- **El lector del registro.** Lo declarado llega en el formato de la exportación —cabecera, las 41 columnas y CLU1
  a CLU39—, y `comprobantes.sire_txt` lo leyó entero, 1 326 comprobantes, sin un cambio. Una prueba con los rótulos
  del archivo real y datos inventados lo fija.
- **Ninguna forma ni ningún nombre**: `no_leidos` se añade, y en el esquema de `documento_anotado` no es obligatorio,
  para que un documento de ayer siga siendo válido.

## [15.0.1] — 2026-10-31

### Corregido

- **El aviso de lo que SUNAT declara en cero ya no habla del asiento.** `TOTAL_CERO_EN_LA_PROPUESTA` decía «No pide
  cuenta ni entra al asiento; si ya no tiene efecto, exclúyelo», que era la regla de la 3.5.0 a la 14.x. La 15.0 la
  dio la vuelta de fábrica y el aviso se quedó contando la de antes: el contador leía que no hacía falta cuenta y el
  Excel se le plantaba pidiéndola. Lo que se pide lo decide la configuración, que la validación no recibe, así que
  el texto se queda en lo que vale con `asentar_sin_efecto_contable` encendido o apagado: «SUNAT lo informa con
  todos los importes en cero, con estado «2»: así declara lo que se da de baja, y el registro lo lleva igual». El
  código del aviso no cambia, y sigue sin decir «anulado». Una prueba nueva lo fija.

## [15.0.0] — 2026-10-31

### El comprobante en cero se asienta de fábrica

**Por qué es una mayor.** No cambia ninguna forma ni ningún nombre: cambia lo que hace el de fábrica. Un
comprobante sin efecto contable —total, IGV y retención en cero, y sin detracción; el que SUNAT declara en cero
cuando el contribuyente lo da de baja— **sale en el asiento** con sus líneas a `0.00` (en una venta, `12` al debe y
`70` al haber), gasta su número de vóucher y **se le pide lo mismo que a cualquier otro**. Quien integre y tenga
uno así sin cuenta verá que su exportación a CONCAR, que ayer salía, hoy se planta en `SinCuenta`. Eso es
incompatible aunque no se rompa ninguna clave, y por SemVer va como mayor.

**Lo que lo trajo.** Un estudio generó el Excel de CONCAR de un mes de ventas y la factura que su cliente dio de
baja no salió: «12 DEBE 0 / 7011 HABER 0 así debe salir». El estudio registra en su sistema lo que SUNAT declara en
cero, para que su registro cuadre con el de SUNAT, y traer esos comprobantes es decisión de quien importa: ponerles
lo que su sistema pide también lo es. La clave `asentar_sin_efecto_contable` existía desde la 3.5.0, pero apagada
de fábrica, y la aplicación que integra el motor no la enseñaba.

**Lo que se pide es lo de su sistema, sin una regla aparte para el cero.** Lo decide lo que exige cada destino con
la configuración del entorno, igual que a una factura con importes en la misma situación: CONCAR, la cuenta, y el
centro solo si esa cuenta lo lleva y los centros están encendidos; CONTASIS, STARSOFT, el CSV y el asiento neutral,
la cuenta; el SIRE, nada, porque el registro de SUNAT no lleva cuentas. Una prueba lo compara caso a caso —seis
destinos por cinco situaciones— y otra ancla lo que se pide, en el diagnóstico y al exportar, para que la
comparación no pase en verde si los dos cambiaran a la vez.

**Lo que no cambia.** El comprobante sigue en el registro que se declara a SUNAT, con la clave encendida o apagada.
Lo que mueve dinero se asienta siempre. Y lo que decide sigue siendo el importe, no el estado que SUNAT le ponga.

**El código.** Solo cambia el de fábrica: el `Campo` de `configuracion.py` y `asiento.asienta_sin_efecto`, que con
la clave ausente ahora dice que sí, así que una configuración guardada antes de la 15.0 también asienta. Lo demás ya
leía el interruptor desde la 3.5.0 —`lineas_del_comprobante`, `faltantes_para`, `numerar_en_orden` y la casilla
`totales.sin_efecto_contable` del diagnóstico, que con el de fábrica se queda en 0—. Los esquemas no se tocan:
describen la casilla de los que no llevan asiento, y eso sigue siendo verdad. La enmienda 0015 del estándar lo
cuenta como era entonces, apagado, y se queda así: es historia.

**Y las promesas pasan a la 15.x.** `contaperu.api` no cambia de nombre ni de firma hasta la 16.0. No había nada
avisando con `RutaObsoleta`, así que esta mayor no retira nada y `_obsoleto.RETIRO` pasa a `"16.0"`, como la 5.0.

### Cómo migrar

- **Quien quiera lo de la 3.5.0 a la 14.x** —sin asiento, sin cuenta ni centro y sin gastar número— lo escribe en
  la configuración general: `"asentar_sin_efecto_contable": false`.
- **Quien suba sin tocar nada**: un comprobante en cero sin cuenta detiene la exportación a un destino que exige
  cuenta, como cualquier otro. Se le pone su cuenta —y su centro, si su sistema lo pide— o se apaga la clave.

## [14.3.0] — 2026-10-28

### Una tasa de IGV que rige HOY ya no se avisa

El 10,5 % de las MYPE de restaurantes, hoteles y alojamiento turístico salía con `IGV_TASA_REDUCIDA`
—«verifica que corresponda»— en **cada una** de sus facturas. Es nivel aviso y nunca bloqueó nada, pero
`fijar_estado` no mira el nivel: cualquier observación deja el comprobante en `observada`, así que un hotel que
factura correctamente tenía todas sus facturas —y con ellas su mes— en el color de «esto necesita que lo mires».
Lo encontró un contador con dos facturas de hospedaje a las que no les faltaba absolutamente nada.

El aviso existe para una tasa reducida que **ya no rige**, y para eso sigue: el 10 % y el 8 % lo dan igual. Lo que
faltaba era la distinción, porque `TASAS_IGV_REDUCIDAS` mezclaba las tres sin decir cuál es la de hoy.

**`catalogos.TASAS_IGV_VIGENTES`** es nueva y aditiva: dice qué rige, la general y el 10,5 %. `TASAS_IGV_REDUCIDAS`
**no se toca**, porque es otra pregunta —qué tasas sabe RECONOCER el motor— y de ella depende `igv.tasa_legal`: una
factura de 2023 al 8 % se sigue leyendo, asentando y exportando igual. La validación pasa de dos salidas a tres: no
cuadra con ninguna tasa conocida (`IGV_NO_CUADRA`, error), cuadra con una reducida que ya no rige
(`IGV_TASA_REDUCIDA`, aviso), o cuadra con una vigente, y entonces no hay nada que decir.

Es el mismo criterio con el que este archivo ya había retirado `CONFIANZA_BAJA` y el aviso de «no lleva IGV»: no se
tiñe de «mírame» lo que solo es una clasificación correcta y visible.

⚠️ **La vigente se busca primero, y eso no es un detalle de orden.** La tolerancia del IGV va en unidades de
IMPORTE (±0,05), así que por debajo de una base de diez soles el 10 % y el 10,5 % son indistinguibles —con base
10, 1.00 contra 1.05 es exactamente 0,05—: recorrer primero las reducidas devolvía el 10 %, que ya no rige, y el
aviso volvía a salir. En un menú de nueve soles, que es el caso más común del sector al que esta tasa sirve. Hay
un caso que lo fija con las dos bases.

**Y el aviso cambia de texto**: dice «una tasa reducida que ya no rige» en vez de «tasa reducida». Desde hoy solo
sale para las retiradas, así que lo que se pregunta ya no es si la tasa es reducida —lo es y está bien— sino si
una tasa que caducó corresponde. Ninguna prueba de los dos repos afirmaba ese texto.

**Y la regla estrena fuente.** El 10,5 % no es un IGV que subió —el reducido sigue en 8 %—: lo que cambió es el
Impuesto de Promoción Municipal, del 2 % al 2,5 %. Ley 32219 (la prórroga de la tasa reducida) y Ley 32387 (el IPM),
citadas ahora junto a la constante. Hasta hoy esta regla no tenía ninguna fuente escrita, solo un «(restaurantes y
hoteles)» en un comentario, lo que contradecía la norma de la casa: ninguna regla sin fuente. ⚠️ Las dos leyes se
tomaron de prensa especializada y **no** del texto en El Peruano ni de SUNAT.

**Sin tramos de vigencia por fecha**, que es una decisión y no un olvido: la validación no mira la fecha del
comprobante, igual que `RETENCION_IGV_TASA`. Una factura de 2023 al 8 % avisa hoy como avisaba ayer. La prórroga
llega hasta el 31-dic-2026 y ese día cambia la constante, con su cita al lado — el molde de
`PLAZO_ANOTACION_MESES`.

## [14.2.0] — 2026-10-25

### Qué sale en el archivo, y con qué correlativo, se pueden preguntar antes de generarlo

Dos cosas que una aplicación necesita para decirle a su contador **qué va a pasar** antes de que pase, y que
hasta hoy solo se podían saber generando el archivo o adivinando. Las dos son aditivas: nada cambia de firma
y nada desaparece.

**Tres funciones de `pipeline/seleccion.py` salen por `contaperu.api`:** `seleccionar` (cuáles entran,
descartando los duplicados), `fuera_de` (cuáles quedan fuera porque ese destino no lleva su tipo — el recibo
por honorarios no va al TXT del SIRE) y `errores_de` (cuáles lo bloquean, con la forma que ya tenían).

El motivo no es de comodidad. Esa es **la misma pregunta que el motor responde al generar**, así que quien
integra tenía dos salidas: generar para saberlo, o reimplementarla. La aplicación en producción eligió lo
segundo —`contaperu.pipeline` es interno por contrato y lo dice en su `__init__`— y su copia se apartó de
ésta sin que nadie de este lado se enterara. Dos códigos respondiendo «¿qué sale?» es lo que hace que una
pantalla prometa 52 comprobantes y el archivo traiga 51.

`etiqueta`, que vive en el mismo módulo, **no se publica**: no decide nada —da formato a un nombre— y su
única dependencia, `serie_y_numero`, ya estaba aquí. Quien la quiera la compone en una línea.

**Y un accesor nuevo del contrato de drivers: `correlativo_con_mes`.** El núcleo numera `070001` —mes más
cuatro dígitos (`asiento.numerar`)— y STARSOFT escribe `0001`, porque «el correlativo de comprobantes o
vouchers debe iniciar siempre en el número uno». Quien integra necesita saberlo para enseñar ese número
antes de generar: si la pantalla pone el mes delante y el archivo no lo trae, promete un correlativo que no
existe. Hasta hoy la única forma era mirar si el módulo del driver tenía una función llamada
`correlativo_de_starsoft` — adivinar por el nombre de un detalle de implementación.

Ahora el driver lo **declara** (`CORRELATIVO_CON_MES`, que solo escribe quien se aparta del núcleo) y el
contrato lo responde. Es la misma lección que `EXCLUYE_TIPOS` en la 2.7 y las cuentas en la 3.0: quien
integra le pregunta al contrato, no al módulo.

### Sin cambios de comportamiento

Ninguna función cambia lo que hace ni lo que devuelve. `seleccionar`, `fuera_de` y `errores_de` son las
mismas que ya corrían dentro del pipeline, y `correlativo_con_mes` solo pone nombre a algo que los drivers
ya hacían. Quien adopte esta versión no ve ninguna diferencia salvo que puede preguntar más cosas.

## [14.1.0] — 2026-10-24

### El recibo por honorarios, leído del XML que SUNAT emite

El motor leía un **recibo por honorarios electrónico** como si fuera una factura, y no por descuido: el XML
que emite SUNAT **declara** `<cbc:InvoiceTypeCode>01</cbc:InvoiceTypeCode>`, igual que una factura, porque el
recibo se emite desde el portal con la plantilla de `Invoice`. El lector le hacía caso.

Lo que sí dice la verdad es la categoría de la retención de su línea, `RET 4TA`, que no está en el Catálogo
05 y que ninguna factura emite. De ahí cuelga el arreglo entero: si falta, el lector se comporta exactamente
como antes. Dos cosas que se midieron y acotan la regla: la seña está **también en el recibo cuya retención
es 0,00**, así que marca el documento y no el importe; y la serie `E###` **no** sirve de seña, porque las
facturas emitidas desde el portal de SUNAT también la llevan —reconocer el recibo por la serie habría dado
falso positivo en todas ellas—.

Con esto cae el hito **C7**, que esperaba el archivo real desde que se escribió.

### Cambios de comportamiento

Quien lea el XML de un recibo recibe otras cifras al adoptar esta versión. Antes entraba observado con un
`TOTAL_NO_CUADRA` de nivel **error** —un diagnóstico falso: lo que no cuadraba era el tipo—, así que nadie
podía estar exportándolo bien.

- **`tipo_cp` pasa de `01` a `02`**, y con él se enciende todo lo del tipo: el recibo queda fuera del TXT del
  SIRE y del registro de CONTASIS, no reclama crédito fiscal, y entra al asiento por su sub-diario propio
  («RH», 15) contra la cuenta de terceros 424101/424102.
- **`total` pasa del neto al bruto** (2 254,00 → 2 450,00 en el archivo medido). El `PayableAmount` de un
  recibo ya viene retenido, y la forma del motor es el bruto con la retención aparte, porque la retención no
  resta del total: la reparte el asiento. Era ya la forma que fijaban cuatro sitios del repositorio.
- **`inafecto` toma el bruto**, y `base_gravada` e `igv` quedan en cero a propósito: antes salían cero **por
  casualidad**, porque el tributo de un recibo se acumula con la clave **vacía** —su `TaxScheme` viene
  vacío— y no se lo encontraba por su código del Catálogo 05.
- **`retencion_4ta` deja de ser cero.** Se lee del `cac:TaxTotal` de la raíz y no del término de pago: en los
  dos recibos reales medidos el único `PaymentTerms` es `FormaPago`. La vía del término se queda detrás, por
  si algún día llega un recibo que sí declare su `02` y la traiga ahí.
- **La identidad del comprobante cambia**, y con ella la detección de duplicados, porque `clave_de` lleva el
  tipo. Es el arreglo funcionando —ahora un recibo leído del XML coincide con el mismo recibo leído del PDF,
  que es como entraban hasta hoy—, pero conviene saberlo antes de adoptar.
- `datos_originales` gana la clave `honorarios` con el neto declarado, la tasa y las dos cifras de las que
  salen los campos. El esquema **no** cambia: ese bloque es espacio libre del productor.

### Lo que no se movió

Ninguna firma, ninguna clave del estándar y ningún archivo de salida: el snapshot de CONCAR (52 casos) sale
idéntico y la conformidad no se tocó. `open-accounting` se queda en 4.0.

### Y de paso

**`tests/test_datos_reales.py` ya mira los `*.xml`.** Las fixtures XML eran el único texto del repositorio
que el guardián de la regla 6 —nunca datos reales— no vigilaba, y son justo las que se anonimizan a mano
desde un archivo real. Se añadió al entrar la del recibo, y los seis que ya había pasaron sin tocar nada.

## [14.0.0] — 2026-10-20

### Un nombre por retención (`open-accounting` 4.0)

El Perú tiene dos retenciones que en castellano se llaman igual, y el comprobante tenía **un** campo llamado
`retencion`. Ese nombre genérico costó dos averías de verdad, y las dos estaban ya documentadas en este
repositorio:

1. Alguien escribió `retencion_4ta` —el nombre específico, el que parece natural— donde el campo se llamaba
   `retencion`. El lector lo filtraba en silencio y **el mes se exportó entero sin su línea de retención**: solo
   se veía leyendo las celdas del Excel. De ahí salió el rechazo de claves desconocidas de `de_dict` (3.10).
2. Una aplicación que integra el motor volcó en ese campo el **3 % del IGV** que SUNAT declara de una factura,
   porque **no había dónde ponerlo**: dos facturas de producción acabaron observadas con `RETENCION_NO_APLICA`
   (20-oct-2026). El aviso del motor era lo único que estaba bien.

La segunda es el **caso real** que la enmienda 0005 esperaba desde que reservó el nombre `retencion_igv`: «un
destino que lo pida». Las dos juntas dicen que el problema no era el mapeo de nadie, era el nombre.

- **`comprobante.retencion` pasa a `comprobante.retencion_4ta`** (enmienda 0034). La grafia es `4ta` y no
  `cuarta` a propósito: la cuenta configurada ya se llamaba `cuentas.retencion_4ta` en los tres drivers y en la
  configuración publicada, así que con el campo escrito igual **la avería 1 es imposible de cometer**.
- **Nace `comprobante.retencion_igv`**, `{porcentaje, monto}`, opcional (enmienda 0005). El XML lo trae en
  `cac:PaymentTerms` con `cbc:ID = "Retencion"` y el lector **ya lo leía y lo tiraba**: llegaba hasta el
  constructor y se cambiaba por un cero. Ausente o `null` significa «nadie lo dijo», que no es lo mismo que un
  monto en cero.
- **No entra en ninguna línea de asiento** —es un hecho del pago, no del comprobante— **pero sí llega a la
  cabecera que ve un driver**, porque la regla de esta casa es que todo hecho del comprobante llegue: lo que la
  justifica es que a STARSOFT se le cayó por el camino un dato que el estándar ya declaraba. Hoy ningún driver
  lo usa; CONTASIS lo pide en su «condición de retención» y lo encontrará ahí.
- **Aviso nuevo `RETENCION_IGV_TASA`** (nivel aviso, nunca error): el porcentaje declarado se aleja más de
  0,5 pp del 3 % (R.S. 037-2002/SUNAT; el 3 % rige desde el 01-03-2014). Avisa **sin mirar la fecha**, la misma
  decisión que la tasa del IGV.
- **`RETENCION_NO_APLICA` se queda y ahora dice adónde ir**: una retención de 4ta en algo que no es un recibo
  sigue avisando, y el texto nombra el campo que sí existe.
- **Quien manda `retencion` lee cuál de las dos quería** (`RENOMBRADOS_EN_4_0`), en vez de «clave
  desconocida»: es lo que no se pudo decir la primera vez.

**Y lo que esta versión NO mueve, que es la mitad que importa:** ni una celda de ningún Excel. De los siete
snapshots congelados, cambia **uno** —el del documento del estándar, y solo el nombre de la clave—; los cuatro
de CONCAR y CONTASIS y los dos de líneas y papeles derivados quedan byte a byte, porque un archivo de salida no
lleva dentro el nombre de un campo. Fue el criterio de salida del cambio y la batería lo comprueba.

`_obsoleto.RETIRO` pasa a la 15.0. No incumple nada: ese módulo no lo usa nada desde la 10.0.

### Cómo migrar

Un renombrado y un número. Si tu documento no trae `retencion`, solo sube `open_accounting` a `4.0`:

```diff
-  "retencion": "160.00"
+  "retencion_4ta": "160.00"
```

La guía entera, con el campo nuevo y lo que no cambia, en `estandar/MIGRAR-A-4.0.md`.

## [13.3.0] — 2026-10-16

**El primer lector de tesorería.** `tesoreria/` llevaba desde la 11.x con el contrato entero y **ningún lector**,
y no era un olvido: su propio módulo decía por qué —«cada parser entra con su archivo delante y su fixture
anonimizado»—. Entraron **80 PDF reales** de un contribuyente peruano de 2026, de dos bancos, y de ahí sale
`contaperu/tesoreria/constancias/`. Cierra el hito **D2a**, que es nuevo: no es D2 —el extracto sigue sin lector,
y es otro papel— ni D1 —las constancias de detracción del Banco de la Nación siguen esperando el suyo—.

**Recibe texto y nunca un PDF.** Es la misma frontera que `comprobantes/sire_txt.py` tiene con el TXT del SIRE y
por la misma razón: el núcleo no toca disco ni abre formatos binarios (`tests/test_frontera.py`). Sacar el texto
es de quien integra, con una librería o con un modelo.

**Y devuelve una lista, no un movimiento.** De un solo papel salen hasta tres, porque la comisión que cobra el
banco es su propio movimiento —la enmienda 0028— y el banco la escribe en su propio renglón. La planilla del BBVA
lo enseña de golpe: un cargo, una comisión interbancaria y una por otra plaza, las tres de la misma cuenta.

### Cinco formatos, que son cinco papeles

| `formato` | Banco | Qué trae de propio |
|---|---|---|
| `bcp_terceros` | BCP | un cargo, sin documento del beneficiario (29 de los 80) |
| `bcp_cce` | BCP | el **RUC** y el CCI, la comisión CCE aparte, e «ITF: Afecta» |
| `bcp_documentos` | BCP (Telecrédito) | **la tabla de documentos que el cargo cancela** |
| `bbva_operacion` | BBVA | la cuenta del beneficiario con su nombre |
| `bbva_masivos` | BBVA | **un cargo con N abonos** y sus dos comisiones |

El tercero es el que destraba lo que se pedía —seleccionar comprobantes, que pueden venir del SIRE, y pasarlos a
pago—: es **el banco declarando qué documentos cancela el cargo**, o sea las `aplicaciones` sin que nadie las
teclee. Sus filas salen como `referencias` del movimiento, cada una con su importe.

### Cuatro reglas que no salen de un papel sino de medirlos todos

1. **La primera cuenta del texto es la de cargo.** En los 38 papeles del BCP es siempre una del contribuyente,
   nunca la del beneficiario. Hacía falta una regla porque la tabla del PDF se deshace al pasarla a texto y «la
   que sigue a *Datos de la cuenta de origen*» no existe como línea.
2. **Los importes se identifican por aritmética y no por posición.** Los tres del CCE —transferido, comisión y
   total— salen en un orden que no es el de sus etiquetas, y de tres números hay una sola partición en la que uno
   es la suma de los otros dos. Eso no depende de cómo se extrajo el texto; la posición sí. **Si no cuadran, no
   sale nada**, y ése es el cuadre que convierte «leí un PDF» en «lo leí bien».
3. **El importe de un pago con documentos es la suma de la columna TOTAL.** Los dos únicos papeles con interés de
   los siete no lo declaran igual: en una letra el `Monto` de arriba lo incluye (33 045,00 + 143,68 = 33 188,68) y
   en una factura no (dice 76 167,55 cuando de la cuenta salen 76 256,80). Con un papel de cada clase **no hay
   regla que escribir**, así que no se inventa: se usan los TOTAL, que no son ambiguos, y el `Monto` declarado
   sirve solo para cuadrar que la tabla se leyó entera.
4. **La misma cuenta escrita de dos formas es la misma cuenta.** El BBVA mete dos dígitos de control en medio en
   la operación suelta y no en la planilla, así que ninguna contiene a la otra; lo que no cambia es en qué acaba.
   Ocho de sus dieciséis papeles venían así.

### Lo que el lector no pone, porque el papel no lo dice

- **El ITF.** El CCE lo declara «Afecta» y no lo cifra. Se asienta con el importe que da el banco y nunca con una
  tasa (John, 13-oct-2026), así que ese movimiento llega por el extracto.
- **El tipo y la serie de un comprobante.** La tabla da «546», que es el número con el que el banco conoce el
  papel, no la terna que lo identifica en el estándar. Inventarlas sería inventar una sigla, así que las filas
  salen como `libre` y es el ERP —o D3— quien las convierte cuando tenga con qué.
- **El banco de un abono** que no esté en la lista de entidades que el propio documento trae al pie.

### El maestro de cuentas no es opcional, y está bien que no lo sea

`Movimiento.cuenta` es el `id` del maestro y no un número, así que el lector pide las `cuentas_bancarias`
declaradas y resuelve el número del papel contra ellas. Eso garantiza que lo que entra al libro apunta a una
cuenta con su 104 y su moneda. Sin ella se niega diciendo el número del papel, que es lo único que hace falta
para declararla.

### Lo que esto NO cambia, y es la mitad de la noticia

- **El estándar no se movió**: `open-accounting` sigue en 3.3, sin un campo nuevo ni una enmienda. Todo cabía en
  `Movimiento` y en `Referencia`, lo que confirma la decisión de la 3.0 de dejar **una sola entrada** para
  tesorería: una constancia y un extracto son la misma forma con otro `origen`. Y que `ORIGENES` ya distinguiera
  `pdf_texto` de `vision` antes de que existiera este lector resultó ser exactamente lo que hacía falta.
- **Ninguna salida cambió.** Los dos snapshots, intactos.
- **La superficie pública crece en un nombre**, `tesoreria.constancias`.

### Lo que los 80 papeles dejaron dicho, y conviene saber antes de integrarlo

**22 de los 80 no dan texto legible** con una librería estándar: sus fuentes vienen sin tabla ToUnicode y lo que
sale son glifos `/0 /1 /2`. O sea que **algo más de una cuarta parte pide OCR o un modelo**, y eso es de quien
integra. `reconocer` los aparta devolviendo vacío en vez de fallar, porque no son constancias rotas: son otra
cosa. Los **58 legibles se leen sin un fallo** y arman **61 movimientos**.

### Un defecto que solo salio al armar el asiento, y no al leer

Las comisiones llevaban **la referencia del pago**, y `Movimiento.clave` es `(cuenta, referencia)` cuando hay
referencia, porque «la del banco basta y sobra: es suya y no se repite dentro de una cuenta». Así que el cobro y
el pago eran **el mismo movimiento** y el motor descartaba el segundo como repetido — con razón: la clave decía
que lo era. De los 61 movimientos que arman los 58 papeles, **tres no llegaban al asiento**.

Se arregló dejando la comisión **sin referencia**, que es la verdad: el banco no le dio ninguna. No se fabrica un
número derivado (`…-COM`), porque inventar una referencia bancaria es de la misma familia que inventar una sigla;
el número de la operación de la que salió se queda en `datos_originales`. Sin referencia, la clave se cae a
cuenta, fecha, sentido, importe y descripción, que es justamente el caso para el que ese camino existe.

Lo que esto dice del método: **leer los 58 papeles sin un fallo no demostraba que sirvieran**. Hizo falta armar
su asiento —58 asientos, 122 líneas, el efectivo cuadrando con lo que dice cada papel— para que el defecto
apareciera. Ahora hay un test por cada mitad.

### Arreglado

- **Cinco números de cuenta reales** que se habían colado en el repositorio, tres de ellos copiados de los PDF.
  Los cazó `tests/test_datos_reales.py`, que es exactamente para lo que existe. Con ellos cayó **uno que estaba
  en `tests/test_tesoreria.py` desde antes y que nadie había visto**, porque el test de CCI solo mira veinte
  dígitos seguidos y ése iba con guiones. Se declararon tres CCI seguros nuevos con su motivo.
- **La portada de `tesoreria/`** decía que no había asiento de tesorería y que esperaba la norma del ITF: las dos
  cosas son falsas desde la 12.9 y la 12.7.

## [13.2.0] — 2026-10-16

**El Libro Diario: el cuarto libro, y el primero que el motor no arma sino que recibe.** Cierra el hito **B13**,
que era el orden 1 de la hoja de ruta. El hueco que tapaba: un ERP no tenía con qué nombrar un asiento de
planilla, de depreciación o de destino. Medido sobre el Libro Diario 5.1 presentado y aceptado de un mes real,
son 12 094 líneas en 1 441 asientos repartidos en 19 sub-diarios, de los que unos 530 no vienen del registro de
compras ni del de ventas.

**Entra un libro y no uno por hecho**, y no es una preferencia: cada uno de esos hechos **ya tiene su libro** en
la RS 234-2006 —el de Planillas, el Registro de Activos Fijos, el de Costos— y los tres asientan en el mismo
Formato 5.1, que es el contenedor genérico. Uno por hecho sería inventar categorías de gasto y llamarlas libros,
que es lo que el `honorario` intentó y se descartó: `libro` es el libro tributario.

### El tercer caso del eje, que la 13.1 no había previsto

Un **origen nuevo que no es un motor**. Sus líneas llegan ya hechas en el bloque `asiento` —que el estándar
admite de entrada desde la 1.0 y el motor lee desde la 5.2— y tienen que llegar así, porque armarlas pediría
reglas que este motor no tiene ni va a tener: una planilla pide las de la planilla y una depreciación el activo
y su vida útil. Lo que el motor aporta no es el asiento: es leer cada línea con su contrato, **cuadrarla**,
darle su huella y llevarla a un destino.

Y se nota lo que la 13.1 compró: **la fila entró y el motor la trató bien sin tocar una línea del motor**. Lo
que hubo que escribir son las tres entradas de las tablas de las capas, y nada más.

### Añadido

- El valor `diario` en el catálogo `tipos_de_libro` del estándar (su catálogo pasa a `1.1`; **la versión del
  documento no se mueve**, que es lo que la enmienda 0011 prometió), con la **enmienda 0033**.
- Su fila en `modelo.RASGOS`, con `origen="asiento"`, sin roles y sin sub-diario — los tres vacíos dicen lo que
  el motor no hace con él, que es casi todo.
- Su camino en las tres capas: `_asiento_del_diario`, `_archivo_del_diario` y `_del_diario`, más
  `armado.desde_lineas_ya_armadas`, que no exige requisitos, no indexa y no numera, pero cuadra.
- `tests/test_libro_diario.py`, con el ida y vuelta cerrado: el archivo neutral vuelve a entrar, rearma la misma
  huella y reexportarlo da el archivo byte a byte.
- Lo declaran **`asiento_contable` y `csv`**.

### Dos decisiones que salieron al hacerlo, las dos con precedente

- **El PLE no lo declara todavía**, y es la ausencia que más dice: es el driver que escribe el 5.1, o sea
  literalmente este libro. Sus filas se construyen recorriendo el índice de comprobantes, y un libro que llega
  armado no tiene índice, así que declararlo habría dado un TXT **vacío con pinta de correcto**. Es el mismo
  criterio con el que `asiento_contable` esperó a declarar tesorería hasta que `exportar` supo escribirla: un
  driver gana un libro cuando sabe escribirlo, no cuando el libro existe. Lo que falta está escrito en su
  `FORMATOS`.
- **El `rol` de una línea de diario es vacío, no un error.** La columna existe en el CSV y en el pre-mayor y lo
  que toca escribir ahí es nada: lanzar sería tratar «aquí eso no se puede saber» como «te equivocaste», y
  dejaría a un destino neutral sin poder escribir un diario que por lo demás está completo.

### Lo que esta versión NO hace

- **No sabe armar ningún asiento de los que recibe**, y no es un pendiente: es la definición del libro.
- **`diagnosticar` de un diario no trae `bloqueantes`, `avisos`, detracciones ni sub-diarios**, por lo mismo que
  no los trae el de tesorería: son del comprobante, y publicarlos en cero diría «se miró y no hay» donde la
  verdad es «aquí eso no existe».
- El `ple` y los tres legacy siguen rechazándolo limpio, nombrando los libros que sí llevan.

## [13.1.0] — 2026-10-16

**«Añadir un libro es añadir una fila» deja de ser una frase.** El repo lo promete tres veces desde la 9.0, y
era verdad a medias: aquella mayor convirtió en tabla **qué es** un libro —`modelo.RASGOS`— y dejó **de qué
bloque salen sus líneas** en un `if origen == "movimientos"` repetido en **siete sitios**, con un `else` que
significaba «comprobantes» sin decirlo. Un cuarto libro añadía un `elif` en los siete, y el que se olvidara
salía tratado como una compra en silencio — el mismo fallo que la 9.0 vino a cerrar, una capa más abajo.

Salió al preguntarse si la arquitectura aguanta lo que viene: inventario, caja chica, rendiciones, asientos de
ajuste. La respuesta fue que **el problema no era dónde estaban las carpetas** —`comprobantes/` y `tesoreria/`
son dos vecinos del núcleo, no los dos contenedores del paquete, y nueve de las trece carpetas son capas que
sirven a todos los libros— sino que un libro nuevo tocaba 63 puntos y 37 eran ramas de código.

### Cambiado · ninguna salida se mueve

- **Las seis capas eligen por tabla**: `CAMINOS_DEL_ASIENTO`, `CAMINOS_DEL_ARCHIVO`, `CAMINOS_DEL_DIAGNOSTICO`,
  `DERIVACION_DEL_ROL`, `BLOQUES_POR_ORIGEN` e `IMPRESORES`, todas tecleadas por `origen`. **No es la tabla
  paralela que la 9.0 prohibió**, y la diferencia es exacta: una tabla paralela se teclea por `tipo` y crece con
  cada libro; éstas se teclean por una **columna** de `RASGOS` y crecen con cada forma de entrar — dos entradas
  para tres libros, y cero entradas nuevas para un libro que reutilice un bloque.
- **`TIPOS_DEL_MOTOR` se deriva** en vez de ser tres nombres escritos a mano, que era la última tabla paralela
  que quedaba. Da la misma tupla, en el mismo orden.
- **La consola dejó de adivinar.** Hacía `if "movimientos" in totales`, o sea deducía de qué libro era la
  respuesta por un síntoma de su forma, y lo hacía porque una puerta solo habla con `api` y `api` no publicaba
  los rasgos. Ahora los publica —`api.rasgos_de`, aditivo— y pregunta por el libro.
- La guarda del motor del dinero **no se convirtió en tabla**: afirma su identidad, no despacha. Su literal pasa
  a ser `MI_ORIGEN` para que se lea como lo que es.

### Añadido

- `modelo.ORIGENES_DE_LIBRO` y `asiento.comun.ORIGENES_CON_MOTOR`, que son las dos mitades de la línea de corte:
  por dónde se entra, y por dónde el motor sabe armar.
- `tests/test_despacho_por_origen.py`, la medida: un guardián por AST que prohíbe decidir por el nombre de un
  origen —con la lista de toleradas **vacía**, de siete a cero—, el inventario de las seis tablas por inclusión,
  y **el libro de mentira**, que mete una fila y comprueba hasta dónde llega sin tocar una línea.
- El test que compara los roles **declarados** con los que el motor **emite**, ejecutándolo. No existía: uno
  comprobaba que la tupla no estuviera vacía y otro anclaba literales medidos una vez. Entre los dos se podía
  declarar un rol de más o dejarse uno fuera sin que nada cayera — que es lo que le pasó a tesorería.
- El guardián del recuento del §8 de `HOJA-DE-RUTA.md`, que ya se había quedado atrás una vez.
- La **propuesta 51**: el inventario permanente (PLE 12.1 y 13.1), anotada y no escrita, porque los códigos de
  esos formatos no están en el repositorio y «ninguna regla sin fuente» lo bloquea igual que bloqueó el grupo 01.

### El nudo que se desata, que es para lo que sirve todo esto

Hasta ahora la fila de un libro y su motor tenían que entrar en el **mismo commit**: los roles se declaran
midiendo lo que el motor emite, y `TIPOS_DEL_MOTOR` era una tupla a mano, así que sin roles no entrabas en la
tupla y sin la tupla no podías medir. Derivadas las dos caras, **una fila entra sola**. Lo demuestra el libro de
mentira: con un bloque sin motor, el motor la para nombrando los que sí origina; con un bloque que ya lo tiene
—el caso de caja chica—, recorre el circuito entero y lo único que la detiene es que ningún driver declare ese
libro, que es la degradación que el estándar promete.

**Y un libro no es una fila: son dos datos.** Lo descubrió el test al escribirse — hace falta la entrada en el
catálogo publicado del estándar, contra el que `Libro` valida su tipo, y la fila de `RASGOS`. Ninguna es código.

### Lo que esta versión NO hace

- **No mueve ninguna carpeta.** La pregunta que la abrió era si las demás debían meterse dentro de
  `comprobantes/` y `tesoreria/`, y la respuesta es no: son capas, y meterlas en un libro cambiaría el eje de
  capas por el eje de libro.
- **No añade ningún libro**, y en particular no hace **B13** —`libro.tipo` creciendo con el catálogo del PLE,
  que es lo que permitiría recibir planilla, depreciación, destino y ajustes—. Es el orden 1 de la hoja de ruta
  y su dato ya está; esto es lo que lo abarata.
- **Caja chica y rendiciones siguen siendo tesorería**, que es lo que la enmienda 0024 decidió: «un pago de
  tributos, un reintegro de caja chica y un depósito de detracción son el mismo hecho con otra contrapartida».

## [13.0.0] — 2026-10-16

**Por qué es una mayor, y no la 12.12 con la que se escribió.** Lo de abajo arregla un libro que se
diagnosticaba en vacío, y arreglarlo **cambia la forma de una respuesta pública**: quien pidiera el diagnóstico
de un libro de tesorería recibía un dict con las claves del comprobante y ahora recibe otro distinto, así que un
`totales.comprobantes` que devolvía `0` hoy es un `KeyError`. Que ese `0` fuera mentira no lo hace compatible: lo
que se rompe es la forma, no la verdad. **Para compras y ventas no cambia ni una clave** —el esquema pasó a ser
un `oneOf` y la rama del registro es idéntica—, así que quien no toque libros de tesorería sube sin mirar.
Se numeró 12.12.0 mientras se escribía y subió a 13.0.0 antes de existir ninguna etiqueta: **es la primera mayor
que rompe una forma y no un nombre**, y por eso la decisión se escribe aquí en vez de darse por sabida.

**El libro que se diagnosticaba en vacío.** `diagnosticar` no tenía camino de tesorería, y **fallaba en
silencio**: con `driver="asiento_contable"` y un libro de tipo `tesoreria` con movimientos dentro, pasaba el muro
de «ese destino no lleva ese libro» —ese driver lo declara desde la 12.10— y seguía por la ruta del comprobante,
donde `comprobantes_de` devuelve lista vacía. Salían todos los contadores en cero y un «no hay comprobantes que
exportar» que era cierto por casualidad: no es que falten, es que ese libro no los tiene. Es lo peor que puede
hacer la operación que existe justamente para que nadie exporte a ciegas — y un mes con un movimiento sin imputar,
que `exportar` sí para, se veía igual que un mes limpio. Sus dos hermanas bifurcan por `libro.rasgos.origen` desde
la 12.9 (`generar_asiento`) y la 12.10 (`exportar`); ésta se quedó atrás, y la 12.11 lo dejó escrito como hueco
conocido en vez de arreglarlo en medio de una mudanza de ficheros.

**Ahora contesta, y lo que contesta es la pregunta de siempre: ¿sale?** Cuántos movimientos trae el mes, cuántos
son una relectura del mismo extracto, cuáles saldrían y qué impediría asentarlos, con las cinco faltas del dinero
y a quién pedirle cada una. **El `motivo` de `que_falta` es la `clave` de la excepción con la que `exportar` se
niega**, y eso lo prueba un test que recorre los cuatro casos por las dos puertas: una describe lo que la otra
hace cumplir, que es la relación que el registro ya tenía entre `faltantes_para` y `exigir_requisitos`.

**Y lo que no es de un movimiento no sale en cero: no sale.** `excluida`, `estado` y `observaciones` son campos
del comprobante, y la detracción, el sub-diario y la contraparte también. Rellenar sus casillas con ceros diría
«se miró y no hay» donde la verdad es «aquí eso no existe» — el mismo fallo que esta versión arregla, en pequeño.
Así que la respuesta de un libro de tesorería **no trae** `bloqueantes`, `avisos`, `detracciones_pendientes`,
`detracciones_pagadas`, `resumen_por_contraparte` ni `sub_diarios`, y tampoco `exige`: lo que un driver exige
(`contrato.exige`) está escrito sobre comprobantes y **ninguno de esos requisitos se comprueba** en este camino,
así que publicar la lista haría creer que sí. El hueco sigue declarado donde ya estaba,
`armado._asiento_de_movimientos`.

### Añadido

- **`asiento.faltantes_de_movimientos(libro, movimientos, config, vocabulario="neutral")`**: lo que impediría
  asentar esos movimientos, todo de una vez y sin parar. Es a `lineas_e_indice_de_movimientos` lo que
  `faltantes_para` es a `exigir_requisitos`, **construida al revés y por un motivo**: a un comprobante se le puede
  preguntar qué le falta sin armar su asiento, porque las reglas son suyas; a un movimiento no —la 104 sale del
  maestro, el lado sale del efecto, la clase sale de la cuenta que resulte—, así que ésta arma, recoge lo que se
  cae y tira las líneas. Copiar las cinco comprobaciones a un segundo sitio las habría dejado envejecer distinto.
- **`asiento.FALTAS_DEL_MOVIMIENTO`**, las cinco con que el asiento del dinero se niega, en el orden en que se
  comprueban, y **`asiento.nombre_de_movimiento`**, la regla de cómo se nombra uno cuando hay que señalarlo: el
  papel que lo prueba, el número del banco si no, el `id_externo` si tampoco.
- `diagnosticar` responde para un libro de tesorería, con `totales` de `movimientos`, `repetidos` y `saldrian`, y
  `faltantes` con las cinco claves siempre puestas —vacías cuando no falta nada, que es como se dice «esto se
  comprobó»—.
- **Las relecturas se cuentan.** `preparar_tesoreria` descarta el movimiento repetido —bajar dos veces el mismo
  extracto es lo normal— y callarlo dejaba una resta que nadie podía explicar.
- **`contaperu diagnosticar` imprime la forma del libro que se le pregunta**: «Movimientos: 2 · saldrían 0 ·
  relecturas descartadas 0» y el «a quién se le pide» de cada falta, sin los bloques de observaciones, de
  detracciones ni de sub-diarios, que un movimiento no tiene. Bifurca donde bifurca el motor, una sola vez y
  mirando `totales`: leer las claves del comprobante con un `.get` cada una es como se imprime un informe a
  medias sin que nadie lo note.

### Cambiado · cambio de comportamiento

- **La respuesta de `diagnosticar` para un libro de tesorería cambia de forma**, porque la que tenía era la de
  otro libro y estaba vacía. `saldrian` es **todo o nada**, y es la diferencia de fondo con un comprobante: uno
  con errores se queda fuera y los demás salen, pero el asiento de un libro de tesorería se arma entero o no se
  arma, así que con una sola falta encima lo que saldría es nada.
- **`diagnostico.schema.json` pasa a ser un `oneOf` de dos formas**, la del registro y la del dinero, cada una
  cerrada (`additionalProperties: false`). La del registro **no cambia ni una clave**. Que la del dinero no valide
  contra la del registro es parte del test: dos formas que se solapan no son dos formas.
- Las cinco faltas del dinero **siguen fuera de `asiento.FALTAS`**, y esta versión es cuando se decidió a
  conciencia en vez de por omisión: esa tabla reparte faltas **por comprobante** —las cuenta por su serie-número y
  las reparte entre `bloqueantes` y `avisos`— y un movimiento no tiene ni una cosa ni la otra. Lo que comparten es
  el trato, no la tabla. Su texto y a quién pedírselas viven en `FALTAS_DEL_DINERO` (`pipeline/diagnostico.py`),
  tecleadas por la `clave` de su excepción para que renombrar una las renombre en los dos sitios.

### Y la deuda que la 12.11 dejó escrita, saldada

- **El diagrama decía «seis destinos» y son ocho**: faltaban `ple` y `ple_plan`, los dos del canal `sunat`. Ahora
  los nombra por canal, en el orden del eje: ERP, SUNAT y legacy.
- **`tesoreria/`, `aplicaciones` y `sunat/` no faltaban del diagrama por descuido**, y decirlo así en la 12.11 fue
  plantearlo mal: ese diagrama es **el recorrido de un comprobante**, y ninguna de las tres está en ese recorrido.
  Lo que sí estaba mal era el texto que lo presentaba, que prometía «las carpetas del paquete». Ahora el diagrama
  cierra con una franja que dice lo que son —el paquete tiene más libros que el comprobante— y el README promete
  lo que el dibujo da. Un inventario de carpetas y el recorrido de un hecho son dos dibujos distintos, y mezclarlos
  era lo que hacía envejecer a éste.

### Cómo migrar

- **Si lees el diagnóstico de un libro de compras o de ventas, no hay nada que hacer**: ni una clave se movió, y
  los dos snapshots de celdas, el del documento y las huellas quedaron intactos.
- **Si lo leías para un libro de tesorería**, lo que recibías eran ceros: `totales.comprobantes`,
  `bloqueantes`, `avisos`, `detracciones_*`, `resumen_por_contraparte`, `sub_diarios` y `exige` ya no están, y en
  su sitio hay `totales.movimientos`, `totales.repetidos` y las cinco faltas del dinero en `faltantes`. El tipo de
  libro dice qué forma esperar, como en el documento del estándar.

## [12.11.0] — 2026-10-16

**El comprobante tiene su paquete.** Desde la 8.2 existe `contaperu/tesoreria/`, que agrupa la forma del dinero
—el movimiento, su imputación, la cuenta, el cuadre—, y no había su espejo para compras y ventas: el hecho vivía
en `modelo/`, lo que el ERP decide en `asiento/`, sus lectores en `lectores/` y la suma del mes en `contable/`.
La asimetría se veía en una tabla: `Movimiento` e `ImputacionDeMovimiento` eran vecinos, y `Comprobante` e
`Imputacion`, que son la misma pareja del otro libro, estaban en paquetes distintos sin más razón que la
historia. Nace `contaperu/comprobantes/` y recibe las cuatro piezas.

**No rompe a nadie, y esa es la condición con la que se hizo.** Las rutas viejas siguen resolviendo porque cada
fachada reexporta los mismos nombres —el patrón de la 6.3.0 y la 6.5.0, no el de la 6.4.0: **no hay ningún
puente con aviso y no se deprecia nada**—. La prueba no es un razonamiento: `tests/fixtures/superficie/1.0.json`
solo **añade** la clave `contaperu.comprobantes` y no pierde ni un nombre, las cuatro claves `contaperu.lectores*`
siguen enteras, y los cuatro snapshots de celdas, el del documento, la caracterización y las huellas quedaron
intactos sin tocarlos.

### Añadido

- **`contaperu/comprobantes/`**, núcleo y hoja como `tesoreria/`, con `Comprobante` y su identidad, `Imputacion`
  y `Parte`, los lectores `xml_ubl`, `sire_txt` y `archivos`, y `resumen.del_libro`.
- **`contaperu/modelo/accesores.py`** con `campo(cosa, nombre)`, y **`contaperu/asiento/comun.py`** con `iso`,
  `limpio` e `indice_de_lineas_por_id`.
- **`contaperu/modelo/coerciones.texto_monto`**, hermana de `texto_tasa`.
- Un test que importa **cada paquete de primer nivel de primero**, con `sys.modules` limpio entre uno y otro.

### Cambiado · nada que adaptar

- `asiento/motor.py` pasa a **`asiento/comprobante.py`**, hermano de `movimiento.py`. `contaperu.asiento.motor`
  nunca estuvo congelado y `contaperu.asiento` conserva sus nombres.
- **`asiento/faltas.py` e `asiento/indice.py` pasan a ser paquetes del mismo nombre**, con el mismo corte y los
  mismos tres nombres de fichero que los dos motores del asiento: `comprobante.py`, `movimiento.py` y `comun.py`.
  Los cortes no hubo que buscarlos —`FALTAS` declara en su docstring que sus filas se cuentan por comprobante, y
  el bloque del dinero lleva desde la 12.7 un rótulo que dice que va FUERA de esa tabla y por qué—, así que lo
  único que se decidió fue dónde va lo que no es de un libro ni del otro: `NoExportable`, la forma de una fila
  (`Falta`), a quién se le pide, `LibroQueElMotorNoOrigina` —que nombra los tipos de libro que el motor sabe
  armar, tesorería incluida— y, en el índice, `exportacion_de` y `entradas_de`. Esas dos últimas resultan ser el
  motivo de que las dos cabeceras tengan `clave`, `identidad()` y `como_entrada()` con esos nombres: son 46
  líneas que preguntan por `libro.rasgos.origen` sin un solo `if`.
- Lo que ya no era verdad en los comentarios que se movían, corregido al moverlos: el rótulo de la 12.7 decía
  «las cuatro» faltas del dinero y son **cinco** desde que entró `CuentaSinClase`, y decía que «las tres primeras»
  endurecen avisos de `revisar_tesoreria` cuando los tres avisos los endurecen las **dos** primeras
  —`CUENTA_NO_DECLARADA` y `CUENTA_BANCARIA_SIN_CUENTA_CONTABLE` son las dos ramas de `SinCuentaDeEfectivo`, como
  dice su propio docstring—; `DETRACCION_DEL_ESTANDAR` decía «estas siete» claves y son **seis** desde que `estado`
  salió en la 2.0, cosa que el propio párrafo explica dos líneas más abajo; y tres citas apuntaban a rutas que esta
  misma versión dejó sin existir (`motor.…` dos veces, `faltas.py` una).
- `contable/resumen.del_libro` se va a `comprobantes/resumen.py` y `contable/resumen.py` la reexporta, junto con
  `AGRUPACIONES` e `IMPORTES`. `AGRUPACIONES` es el `enum` de un esquema público, así que moverla sin dejar la
  ruta habría cambiado el contrato OpenConta por un refactor: no cambió, y `generar_openconta.py --comprobar` lo
  dice sin regenerarlo.
- `modelo/__init__` resuelve los trece nombres del comprobante **perezosamente**. No es estilo: sin eso,
  `import contaperu.comprobantes` moría con `ImportError` mientras `import contaperu.modelo` seguía pasando.

### Cuatro copias que eran una, y una quinta que apareció buscándolas

El accesor «objeto o diccionario» estaba escrito **cuatro** veces —`asiento/movimiento.py`, `asiento/indice.py`,
`tesoreria/imputaciones.py` y `aplicaciones.py`—, y **dos de ellas llevaban un docstring citando los tres
defectos que nacieron justamente de no tenerla en un solo sitio**. La cuarta no estaba en el inventario: salió
al buscar las otras tres.

`indice_de_lineas_dadas` e `indice_de_movimientos_dados` eran **el mismo bucle** —mismo enlace por
`linea.documento.id_externo`, mismos tres rechazos, mismo tramo `desde`/`hasta`—; solo cambiaban la excepción, el
sustantivo de los mensajes y con qué se arma la cabecera. El docstring del segundo ya lo admitía: «hermana
exacta». Los textos de los tres mensajes **no cambian ni una letra**, porque los lee quien integra; comprobado
mutando los tres rechazos uno a uno, y los tres hacen caer tests.

### Lo que esta versión NO hace

- **`tributos/` no se movió**, y es una decisión y no un olvido: es el paquete de lo **peruano** —casi entera la
  tupla `PERUANOS`— y la hoja de ruta lo reserva para `jurisdicciones/pe` (hito **J4**). `comprobantes/` dice QUÉ
  es un comprobante; `tributos/`, DÓNDE rige. Meterlo dentro habría obligado a sacarlo otra vez.
- **`diagnosticar` sigue sin camino de tesorería**, y conviene decirlo porque no se ve: con
  `driver="asiento_contable"` y `libro.tipo="tesoreria"` pasa el chequeo de «ese destino no lleva ese libro»
  —porque ese driver sí lo declara— y sigue por la ruta de comprobantes, devolviendo todos los contadores en
  cero sin mirar un movimiento. Sus hermanos `exportar` y `generar_asiento` sí bifurcan por
  `libro.rasgos.origen`. Es un hueco conocido, no una regresión de esta versión.
- El `alt` del README decía «las ocho carpetas del paquete» y eran **catorce** desde hace varias versiones: ese
  recuento no lo vigila ningún test. Queda corregido, y el diagrama al día en lo que esta tanda movió — sigue
  debiendo `sunat/`, `tesoreria/` y `aplicaciones`, y los destinos son ocho y no seis.

## [12.10.0] — 2026-10-14

**El archivo del dinero, y el ida y vuelta cerrado.** La 12.9 dejó el asiento de tesorería pedible y sin destino
al que mandarlo; aquí el driver neutral declara el libro —su formato es el estándar mismo, que lleva los tres— y
escribe el documento completo. Con esto el hito **D6a** está cerrado: un ERP puede cargar sus movimientos,
imputarlos y recibir su asiento en el estándar, sin pasar por ningún formato legacy.

**Ninguna salida de compras ni de ventas se mueve**: los cuatro snapshots de celdas y el del documento, intactos;
ninguna huella cambia. Lo que una respuesta de compras gana es `movimientos` en cero y `_exportacion.movimientos`
vacía, y está en el diff de la caracterización.

### El ida y vuelta, en los dos sentidos

Es lo que de verdad prueba que un formato sirve, y el de tesorería promete **más** que el de compras:

- **Reexportarlo da el mismo archivo byte a byte.** El bloque `asiento` que trae manda y no se rearma (5.2), así
  que un ERP que lleve él el asiento ve salir sus cuentas y no las que el motor derivaría — hay un test que cambia
  una divisionaria a mano para comprobarlo.
- **Rearmarlo da la misma huella y las mismas líneas.** El archivo lleva los `movimientos` **y sus
  `imputaciones_de_movimientos`**, así que quitándole el `asiento` el motor lo vuelve a armar igual. El de compras
  no puede prometer esto porque no escribe su bloque `imputaciones`, y la asimetría tiene su razón escrita: allí
  el esquema exige `id_externo` en todos los comprobantes cuando ese bloque no está vacío, y un mes cuyo productor
  no puso ids daría un documento que falla su propio esquema. En tesorería ese riesgo no existe — **todo
  movimiento que se pudo asentar ya tiene su `id_externo`**, porque sin él no habría encontrado su contrapartida.

### El último booleano de antes de la 9.0

El nombre de un archivo salía de `'VENTAS' if libro.es_venta else 'COMPRAS'`, así que el de tesorería se habría
llamado **«COMPRAS»**. Se arregla con un rasgo más en la tabla, `etiqueta_de_archivo`, y no con un diccionario en
`drivers/kit/nombres.py`: eso habría sido una tabla paralela a `modelo.RASGOS`, que es exactamente lo que la 9.0
vino a quitar. Añadir un libro vuelve a ser añadir una fila, y el archivo sale
`ASIENTO_CONTABLE_TESORERIA_202610_<RUC>.json`.

### Añadido

- **`asiento_contable.FORMATOS["tesoreria"]`**, y `desde_lineas` escribiendo **el bloque del que salió el
  asiento** —`comprobantes` o `movimientos`, que lo dice la tabla— sin un solo `if` en el driver: las dos
  cabeceras contestan `como_entrada()` y la clave la pone `asiento.entradas_de`, hermana de `exportacion_de`.
- **`asiento.indice_de_movimientos_dados`**, la vuelta de `lineas_e_indice_de_movimientos`: de unas líneas dadas
  al índice de qué tramo es de qué movimiento, por el mismo `documento.id_externo` que usa el otro camino. Con su
  `LineaSinMovimiento`, hermana de `LineaSinComprobante`.
- **`armado.desde_movimientos` y `armado.por_movimiento`.** Las dos entradas —generar las líneas o reconocerlas—
  van en **una** función y no en dos, al contrario que en el camino del comprobante, y se dice por qué: allí son
  dos porque una pide requisitos y la otra no pide correlativos, y aquí no hay ni una cosa ni la otra.
- **`salida.generar_de_movimientos`** y el dispatch por `libro.rasgos.origen` en `exportar_archivo`, en el mismo
  sitio relativo que en `generar_asiento`. **No selecciona ni mira errores, y no es un olvido**: `seleccionar`,
  `fuera_de` y `errores_de` están escritos sobre `excluida`, `estado` y `observaciones`, y un movimiento no tiene
  ninguna de las tres.
- **`Exportado` gana `movimientos` y `por_movimiento`**, y la respuesta las dos claves, como `_asiento` ya hacía.
  El resumen de un libro de tesorería cuenta **los repetidos** —«el resumen de una exportación cuenta lo que se
  dejó fuera», y aquí lo que se deja fuera es la relectura del mismo extracto— y lleva el ITF aparte de los
  cargos, con el mismo criterio que `revisar_tesoreria`.
- **`configuracion.NO_SON_CONFIGURACION`**: las dos imputaciones viajan dentro de la configuración y ninguna **es**
  configuración. Estaba dicho en un sitio y hacía falta en tres, y la segunda apareció al exportar el primer libro
  de tesorería — `armado.config_para` la rechazaba como «clave desconocida», que es cierto y no ayuda. Ahora
  `errores_de_configuracion` dice dónde va de verdad, y el invariante que vigila qué claves lee un driver **lee
  esa tupla** en vez de repetirla.
- **`LibroQueEseDestinoNoArma`**, para un destino que declare un libro de movimientos y no arme asientos. Hoy no
  se dispara con ningún driver de serie, y ése es el momento de ponerla: lo que saldría es un archivo vacío con
  pinta de correcto.

### Qué falta todavía

- **El sistema legacy**, que es el hito **D6c** y lo único de D6 que de verdad espera un dato: un archivo del
  sub-diario de bancos que CONCAR haya aceptado, con el que vendrán su clave de sub-diario y su numeración
  —hermana de `numerar_en_orden`, que no se puede parchear porque empieza por `tipos_sin_sigla` y un movimiento no
  tiene `tipo_cp`— y una letra por libro en las `COLUMNAS_ELEGIBLES` de los tres drivers legacy. Hasta entonces un
  destino de vocabulario legacy se niega con `libro_que_todavia_no_se_numera`.
- **El CSV**, aunque su canal sea `erp`: escribe la columna `rol`, que es vocabulario de un destino, así que entra
  con los legacy.
- **`tipo_cambio` de un movimiento**: no existe en el modelo. Para el ERP base no cambia ningún importe; para
  CONCAR es una columna, y entra con su enmienda.

## [12.9.0] — 2026-10-14

**El asiento del dinero se puede pedir.** El núcleo sabía armarlo desde la 12.7 y el motor declaraba ese libro
como suyo desde la 12.8; lo que faltaba era el camino, y con él `api.generar_asiento` sobre un libro de tesorería
devuelve sus líneas, su cuadre y su huella. Es el hito **D6a**, y resulta que **no esperaba ningún archivo ni
ninguna norma**: la regla que gobierna esto estaba publicada con su fuente desde el 10-oct-2026
(`efectos_de_tesoreria`, NIC 7), y con ella más la imputación que pone el ERP más la 104 del maestro salen las
cinco formas.

**Ninguna salida de compras ni de ventas se mueve.** Los cuatro snapshots de celdas y el del documento, intactos;
ninguna huella cambia. Lo único que una respuesta de compras o de ventas gana es la clave `_asiento.movimientos`
vacía, y está en el diff de la caracterización, línea a línea.

### El dispatch, una sola vez y dicho por la tabla

De qué bloque del documento salen las líneas lo dice `libro.rasgos.origen`, y la decisión ocurre **en una línea de
`armado.generar_asiento`**: ni un `if es_tesoreria` más adentro. Para eso ese rasgo existe y para eso es singular.

- **`preparar_tesoreria`**, hermano de `preparar` y no un parámetro suyo: su promesa es distinta hasta en la firma
  —`preparar` dice «el libro y **todos** los comprobantes»— y sus pasos no se parecen. Lee los `movimientos`,
  **descarta las relecturas por su clave** —bajar el extracto dos veces es lo normal, y asentarlo contaría el
  dinero dos veces—, casa la imputación de cada uno y aplica la configuración hacia el destino.
- **La imputación se casa contra TODOS los movimientos**, no solo contra los que entran: una que nombre el
  descartado por repetido es correcta, y rechazarla sería castigar una relectura.
- **El camino de los movimientos no pasa por `exigir_requisitos` ni por `no_caben`, y se dice por qué**: las dos
  están escritas sobre un comprobante —`faltantes_para` les pregunta por su tipo, su moneda, su detracción—, así
  que llamarlas con una lista vacía devolvería «nada falta» sin haber comprobado nada. Lo que le falta a un
  movimiento lo exige el propio asiento. **El hueco queda declarado**: el día que un destino exija algo que valga
  para una línea de tesorería —el candidato es `denominacion`, que mira cuentas y no comprobantes— ese requisito
  necesita su hermano.

### Añadido

- **`pipeline.preparacion.preparar_tesoreria`** y, en `pipeline.armado`, `ORIGENES` y `por_entrada`.
- **`_asiento.movimientos`** en la respuesta, con la misma forma que `comprobantes` —identidad, tramo de líneas y
  huella— y su esquema publicado, `movimiento_de_la_respuesta.schema.json`, que declara **las dos ramas de la
  identidad**: con el número que dio el banco basta ese número, y sin él hacen falta la fecha, el sentido, el
  importe y la descripción.
- **Las dos claves van siempre**, la del origen del libro con sus entradas y la otra vacía. Es literalmente cierto
  —un libro de tesorería no tiene comprobantes— y le ahorra dos formas a quien lee la respuesta. `ORIGENES` se
  **deriva** de `modelo.RASGOS`, así que el día que la tabla gane una fila con otro origen la respuesta gana su
  clave sola y el esquema se pone rojo por quedarse atrás.
- **El maestro de cuentas bancarias llega por la configuración** y el núcleo acepta las dos formas: la **lista**
  que declara `Campo("cuentas_bancarias", "lista")` —lo que una pantalla de ajustes edita— y el **diccionario**
  indexado por `id` —como se usa—. Se normaliza en el núcleo en vez de guardarlo transformado, que daría a una
  misma clave dos tipos según por dónde entre y la haría fallar su propia validación al volver a pasar por
  `armado.config_para`.
- **`estandar/enmiendas/0032`**: el `documento` de una línea de tesorería. No entra ni sale ningún campo —es
  descriptiva—, y dice lo que el estándar no decía: que `documento` no implica «comprobante de SUNAT». Va sin
  `tipo_cp`, con el precedente de la línea de la detracción, y su `id_externo` es el del **movimiento**. El
  catálogo de `roles` pasa a su **2.1**: `tesoreria` deja de estar reservado y se declara derivado con su regla.
  **El estándar se queda en 3.3 y avanza su tag**, que es lo que la regla manda para una descripción y un catálogo
  (precedente: la enmienda 0021).

### Qué falta todavía, dicho antes de que se note

- **El archivo.** Ningún driver que viaje en el paquete declara este libro en sus `FORMATOS`, así que `exportar`
  —y `generar_asiento` con un destino de serie— lo rechaza nombrando los libros que sí lleva. Declararlo antes de
  tener el camino de `exportar` dejaría a esa puerta dando el mensaje engañoso que la 12.6 quitó, así que la D se
  prueba con un driver de prueba (`tests/drivers_de_prueba/erp_tesoreria.py`), como `diario_json` probó lo que
  pedía STARSOFT.
- **La numeración.** Con vocabulario legacy el libro se para en `LibroQueTodaviaNoSeNumera`: eso espera el archivo
  del sub-diario de bancos que CONCAR haya aceptado, que es el hito **D6c** y lo único de D6 que de verdad
  esperaba un dato.

### Corregido

- **Una línea que no compraba nada, quitada en vez de justificada.** `preparar_tesoreria` validaba además el
  maestro «para decirlo en la puerta», y al romperla no caía ni un test: el núcleo ya da el mismo error y lo da
  antes de armar una línea. Es la regla de la casa aplicada al revés de lo habitual — si al romper una línea ningún
  test cae, o falta el test o falta la línea.
- **La prosa que dejó de ser verdad con la 12.8**, que se había quedado atrás en tres sitios: el comentario de
  `modelo.RASGOS` seguía diciendo que la tabla «ya no coincide con `TIPOS_DEL_MOTOR`» (vuelve a coincidir), y
  `ARQUITECTURA.md` seguía diciendo que los roles de tesorería están vacíos y que el archivo del sub-diario diría
  si el 42 de un pago es `tercero` o `contrapartida` — lo contestó el catálogo el 11-oct, no un archivo.
- **D6 se parte en cuatro en la hoja de ruta** (`D6a`-`D6d`) y sale de detrás de D3 y D5, donde no tenía que
  estar: asentar un movimiento ya imputado no necesita conciliar, porque la contrapartida es un hecho declarado y
  no una conjetura — y lo que D3 producirá son aplicaciones con `origen: propuesto`, que no cuentan para ningún
  saldo.

## [12.8.0] — 2026-10-13

**El motor origina el libro del dinero.** `TIPOS_DEL_MOTOR` pasa de dos a tres, y el tercero entra **por su propia
puerta**: no se enseñó a la de los comprobantes a sacar un asiento de tesorería, se le abrió la suya. La de los
comprobantes sigue siendo de comprobantes y lo dice.

**Ninguna salida de compras ni de ventas se mueve.** Los cuatro snapshots de celdas y el del documento, intactos.

### Lo que esto obligó a partir, que es el trabajo de verdad

El repositorio tenía escrito en cinco sitios «el motor no origina tesorería», y **cada uno lo decía por una razón
distinta**. Separarlas es casi toda esta versión:

- **`roles` ⟺ el motor lo origina** pasa a ser **`roles` ⟺ la regla los deriva**. Tesorería declara los suyos
  —`tesoreria`, `tercero`, `principal`— **medidos ejecutando el motor**, que es lo que su propia nota prometía
  desde el 10-oct: *«los roles se declararán medidos, ejecutando el motor, el día que emita su primera línea»*.
- **`sub_diario` vacío ⟺ no se origina** pasa a **⟺ no se NUMERA**, que es lo que de verdad significaba: el motor
  sabe armar su asiento y no sabe numerarlo, porque numerar es por sub-diario y el suyo espera el archivo real que
  diga cuál es. Lo comprueba una falta nueva, `LibroQueTodaviaNoSeNumera`, que además **cierra en voz alta la
  puerta legacy**: hasta hoy ese camino reventaba con un `KeyError` pelado, fuera del contrato de errores.
- **«Sin `sub_diario` y `cuenta_contraparte` no se puede armar un asiento»** era falso, y tesorería es la prueba.
  Las tres cosas que ese bucle exigía —el lado fijo, el otro lado, y la cuenta con la que se salda— son
  consecuencia de **una sola**: que el libro fije el lado. Ahora el bucle recorre los libros que lo fijan, y se
  añade la equivalencia que la tabla ya tenía escrita en prosa: **la contrapartida la pone la imputación
  exactamente cuando el lado no lo fija el libro**.
- Y el bucle de los que **no** lo fijan se queda con su conjunto **nombrado**, porque al mover tesorería de un lado
  al otro estuvo a un paso de quedarse vacío — y un test que deja de comprobar es el único que no avisa.

### El rol `tesoreria` deja de estar reservado, y lo desbloqueó una fuente

No una decisión: el **elemento 10 del PCGE 2026**, «Efectivo y equivalentes al efectivo» (p. 17), que es palabra
por palabra lo que el catálogo del estándar define como ese rol. Con eso la regla distingue las tres líneas de un
libro de tesorería sin adivinar: lleva `contraparte_doc` → `tercero` (la decisión del 11-oct); su cuenta empieza
por `10` → `tesoreria`; si no → `principal`.

La rama va **antes** de las otras dos, y no es un detalle: las dos leen `rasgos.sentido_contraparte`, que en un
libro cuyo lado lo dice cada operación **levanta** en vez de contestar. El que sigue reservado es `contrapartida`,
para el diario que produce un ERP (B13).

### Añadido

- **`lineas_e_indice_de_movimientos`**, hermana de `lineas_e_indice_del_libro` y con la misma forma de salida, para
  que lo que viene después —cuadrar, hashear, escribir— no sepa de cuál de las dos salió.
- **`CabeceraDeMovimiento` y `MovimientoDelAsiento`**, gemelos de los del comprobante. **No se reutiliza
  `Cabecera`**: está anclada campo a campo contra el `$defs/comprobante`, así que meter un movimiento dentro haría
  que `como_comprobante()` escribiera un comprobante que no existe. Su `como_movimiento()` valida contra
  `$defs/movimiento`, con la misma disciplina.
- **`identidad_de_movimiento`**, que es `Movimiento.clave` escrita, con un test que comprueba que el diccionario
  reconstruye la tupla para que no puedan separarse.
- **`exportacion_de` cambia de clave, no de forma**: devuelve `{"huella", libro.rasgos.origen: [...]}` —
  `comprobantes` o `movimientos`—. **Para esto `RASGOS.origen` es singular**, y quien lee la respuesta sabe qué hay
  dentro sin mirar. La identidad la pregunta a la entrada en vez de resolverla ella, que es lo que permite que la
  misma función sirva para los dos.
- **El maestro de cuentas bancarias es configuración** (`cuentas_bancarias`), decisión de John del 13-oct-2026.
  Tiene a su favor algo que el diseño no había visto: **la aplicación que integra el motor ya lo trata así**, con
  su pantalla de ajustes. Lo que valida cada cuenta sigue siendo `tesoreria.leer`, que existe desde la 8.2.
- **Diez casos más** en `tests/test_asiento_movimiento.py`.

### Cambiado

- **`por_cuenta` de un libro de tesorería ya deriva sus roles** (`roles_derivados: true`), donde antes contestaba
  que era una pregunta sin respuesta.
- **Dos barridos de roles comparan ahora contra los de SU libro** y no contra todos los que el motor emite: el
  séptimo sale del libro del dinero y de un comprobante no puede salir. Y el que exige que todos los roles tengan
  clase **necesita los dos libros**, que es la prueba de que ese rol dejó de estar reservado por una razón.
- **La prosa que dejó de ser verdad**, en seis sitios: `revisar_tesoreria` y su texto del MCP ya no dicen que el
  asiento «espera tres datos que no tenemos», sino que mirar y asentar son dos preguntas distintas.

## [12.7.0] — 2026-10-13

**El motor sabe armar la línea de diario de un movimiento de tesorería, y todavía nadie se la pide.** Es el grano
más fino de «el motor va primero»: la regla entra con sus casos y sin consumidor, y lo que la pide llega después.

**Y no hubo que inventar ni una regla contable**, que es lo que hizo posible esta versión. La que gobierna esto ya
estaba publicada con su fuente en el catálogo del estándar (`efectos_de_tesoreria`, NIC 7): una **entrada** lleva
la cuenta de efectivo al DEBE, una **salida** al HABER, y una **transferencia** es el único efecto cuyas dos patas
son cuentas declaradas. Con eso, la imputación que pone el ERP y la 104 del maestro salen las cinco formas.

**Ninguna salida se mueve.** `lineas_e_indice_del_libro` sigue parando ante un libro de tesorería: originarlo es
la versión siguiente.

### Añadido

- **`contaperu/asiento/movimiento.py`**, hermano de `motor.py` y **no una rama suya**: no comparten ni una regla
  —allí hay IGV, detracción, honorarios y notas; aquí hay dos caras y un importe— y meterlo dentro habría puesto un
  `if` en la primera línea de la función más cara del repositorio. Lo que sí comparten es todo lo que viene
  después: `LineaDiario`, el cuadre, la huella y el resumen no saben de dónde salió una línea.
- **`lineas_del_movimiento`**, con las cinco formas: el pago a un proveedor, el cobro, la comisión bancaria, el
  reparto de un cargo que paga tres facturas y el traspaso entre cuentas propias. Cada asiento **cuadra por sí
  solo**, sin tolerancia.
- **`cuenta_de_efectivo`**, que resuelve la 104 del maestro en un solo sitio, y **`traspasos_en_dos_patas`**, que
  caza el traspaso declarado por sus dos movimientos — desde uno solo no se puede ver, que es por lo que
  `Movimiento.efecto` nunca devuelve `transferencia`.
- **Cuatro faltas**: `MovimientoSinImputar`, `SinCuentaDeEfectivo`, `TraspasoEnDosPatas` y `CuentaSinClase`. Van
  **fuera de la tabla `FALTAS`** por lo mismo que `LibroQueElMotorNoOrigina`: esa tabla reparte faltas por
  comprobante, contándolas por su serie-número, y un movimiento no tiene ninguna de las dos cosas. Las tres
  primeras **endurecen avisos que ya existen** —`revisar_tesoreria` dice hoy lo mismo sin parar nada—, y la razón
  de que ahora paren es que mirar no obliga a nada y asentar sí: lo que falta ya no se puede reportar, porque no
  hay línea que escribir sin ello.
- **La cuenta del ITF en la configuración** (`cuentas.itf`, por defecto `641201`): la `6412` del PCGE 2026
  —«Impuesto a las transacciones financieras», p. 40— escrita a seis dígitos como todas las de ahí.
- **`tests/test_asiento_movimiento.py`**, con 28 casos.

### El ITF se asienta, y su fuente es el documento

Un pago de 2 000 con 0,50 de ITF **son dos asientos** ([enmienda 0028](estandar/enmiendas/0028-un-cargo-del-banco-es-su-propio-movimiento.md)):
el del pago, y `6412` contra la cuenta de efectivo. Su importe **nunca se calcula**.

Lo desbloqueó un criterio de John (13-oct-2026): *«el ITF se registra en base a lo que dice la constancia de pago o
los movimientos bancarios… un asiento contable se da por hechos fehacientes y sustentados (vóucher de pago o estado
de cuenta)»*. **Eso es su fuente**, y es exactamente la que la primera regla de la casa admite — la norma, la
resolución **o el archivo real**. Hasta aquí se daba por bloqueado esperando la tasa del ITF, y la tasa no hace
falta: el banco ya cobró y el extracto lo prueba. El `40181`, su pareja de pasivo, **no entra**: el banco ya lo
retuvo, así que no queda nada por pagar.

Y `movimiento.itf` **no se resta** del importe del pago. Restarlo descuadraría el asiento y escondería un cargo que
el banco sí hizo.

### Las decisiones que se escriben una vez porque entran en la huella

- **El orden de las líneas es el Debe primero**, que es lo único que compras y ventas ya cumplían.
- **El documento de la línea no lleva `tipo_cp`**: un vóucher del banco no es un comprobante de SUNAT, el mismo
  precedente que la línea de la detracción.
- **El `medio_pago` va en la línea del efectivo y en ninguna otra**, que es para lo que estaba reservado desde la
  11.0: de un pago en dos patas, solo una se movió por un medio.

### Cambiado · documentación

- **Una predicción de la 9.0 se cumplió y se dice.** `ARQUITECTURA.md` decía que el eje del libro «no acerca el
  asiento de un movimiento bancario» porque sus funciones parten de un `Comprobante`, y que un pago necesitaría
  **su propio camino de generación y no un tercer valor en este eje**. Es exactamente lo que pasó.
- **El recuento del eje sube**: hoy son veintiuna funciones —dieciocho de `asiento`, quince en la superficie
  congelada— y los cuatro documentos que lo dan se mueven con él. Lo caza un test que existe para eso.

## [12.6.0] — 2026-10-13

**Las tres puertas dan ahora la misma razón para la misma causa.** Pedirle a un destino un libro que no lleva
—hoy, tesorería— contestaba tres cosas distintas, y dos de ellas mentían. Es la primera de las cinco versiones del
asiento de tesorería para el ERP base: la que limpia el camino sin añadir nada de tesorería todavía.

**Ninguna salida se mueve.**

### Corregido

- **`generar_asiento` nunca llamaba a `drivers.formato_de`**, así que con un libro de tesorería moría en el único
  muro que tiene —«No hay comprobantes que procesar»— diciendo que faltan comprobantes donde lo que pasa es que
  ese destino no lleva ese libro. Ahora lo comprueba **antes de preparar nada**, exactamente como `exportar` desde
  la 9.1 y por el mismo motivo escrito. Llegaba con tres versiones de retraso: la 9.1 arregló una puerta y nadie
  miró las otras dos.
- **`diagnosticar` contestaba «no hay comprobantes que exportar»**, que es cierto y engañoso a la vez. Ahora lo
  dice: `el destino 'concar' no lleva libros de tipo 'tesoreria'`, con `pedir_a: sistema` —lo que se cambia es el
  destino, no el mes— y nombrando los que sí lleva. **Y no lanza**, porque esa operación pregunta en vez de hacer:
  su contrato es describir, y la degradación tiene la forma de siempre, hermana de `_sin_configuracion`.

### Añadido

- **`tesoreria.por_id(cuentas)`**: el maestro indexado por el `id` con el que un movimiento nombra su cuenta —y
  del que sale su 104—. Estaba escrito a mano dentro de `revisar_tesoreria`, y el asiento de tesorería lo necesita
  en otro sitio: dos copias de la misma búsqueda es como se separan. Hereda la puerta de `leer`, así que dos
  cuentas con el mismo `id` siguen sin pasar.
- **Cuatro casos** en `tests/test_tesoreria.py`, uno por puerta y uno por `por_id`. Y el que ya recorría los ocho
  destinos **deja de cablear «compra, venta»**: ahora deriva lo que cada uno lleva de sus propios `FORMATOS`, para
  que el día que un destino lleve tesorería no haya que editar el test — que es justo lo que va a pasar.

## [12.5.0] — 2026-10-13

**Una factura al crédito dictada por un ERP exportaba su fecha de emisión como vencimiento.** Lo destapó John
preguntando cómo funciona una factura de 10 000 pagada en tres partes: en el documento de ejemplo, con sus tres
cuotas declaradas, `vence` salía nulo. El colapso de las cuotas vivía en el lector del XML, así que **el mismo
dato leído traía vencimiento y dictado no lo traía** — la misma asimetría entre el objeto y el diccionario que la
12.0.1 corrigió tres veces en tesorería, ahora entre dos puertas de entrada.

**Y no era cosmético.** El vencimiento viaja en el `documento{}` de cada línea del asiento, y de ahí lo escriben
**CONCAR en su columna U y CONTASIS en sus columnas B, X y AD**. Un ERP que dictara su factura al crédito con tres
cuotas futuras exportaba, en esa columna, el día en que se emitió.

### Corregido

- **`Comprobante` deriva `fecha_vencimiento` de sus `cuotas`**, y el lector del XML deja de hacerlo: una regla,
  un sitio. Con un calendario declarado, el vencimiento es la fecha de la última cuota.
- **Las cuotas mandan sobre un vencimiento que las contradiga.** Es la misma precedencia que ya tenía
  `condicion_pago`, que pasa a `credito` cuando hay cuotas aunque el documento no lo diga en letras: con un
  calendario delante, el vencimiento no es una opinión. Sin cuotas no se toca nada.

### Cambio de comportamiento, que se anuncia

**La huella se mueve para un documento que declare cuotas y no declare vencimiento**, porque el vencimiento viaja
dentro del `documento{}` de la línea. En la práctica no afecta a nadie: `cuotas` es un campo de la 12.2.0, de
anteayer, y los cuatro snapshots de celdas y el del documento **no se movieron** —ninguno de sus casos declara
cuotas—. Lo que cambia es el valor que sale, y cambia **de uno equivocado a uno correcto**.

Para quien lea un XML no cambia nada: se comprobó contra tres facturas reales al crédito y las tres dan el mismo
vencimiento que antes.

### Añadido

- **Cuatro casos** en `tests/test_cuotas.py`: el vencimiento de un documento dictado, la precedencia de las cuotas
  sobre un vencimiento que las contradiga, que sin cuotas no se toque nada, y el que **mide el cambio**
  —`test_las_cuotas_no_mueven_ninguna_cuenta_y_solo_mueven_el_vencimiento`, que recorre el asiento campo a campo y
  exige que lo único distinto sea `documento.fecha_vencimiento`—. Ese reemplaza al que afirmaba que las cuotas no
  cambiaban ningún asiento, que era verdad en la 12.4 y dejó de serlo a propósito.

## [12.4.0] — 2026-10-12

**El pendiente, que es un número, y ninguna columna de estado.** Cierra el trabajo que la 12.2 y la 12.3
prepararon: con las cuotas guardadas y las aplicaciones en el contrato, esta versión **deriva** cuánto queda por
cobrar o por pagar de cada documento, y lo suma por contraparte.

**La decisión que la ordena es de John, el 12-oct-2026**, y simplificó el diseño: el enum `por pagar | pagado` no
se necesita, porque se infiere del saldo de cada comprobante. Así que **no hay ningún campo de estado** —ni en el
estándar, ni en el modelo, ni como rasgo del libro— y la palabra es una lectura del número. El estándar **no se
mueve**: sigue en `open-accounting` 3.3, y esto es todo motor.

Cuatro evidencias lo respaldan, dos de fuera y dos de casa: **ERPNext no tiene columna de estado** y suma importes
con signo agrupados por `against_voucher`; **Odoo escarmentó dos veces** por tener un marcador al lado del número
—en su 19, borrar un `full.reconcile` deja el marcador nulo en líneas que la interfaz muestra conciliadas, y la
recomendación es leer `amount_residual`—; **la aplicación que integra el motor ya lo decidió así** («`pendiente`
se DERIVA… No hay columna de estado»); y **este repo ya lo hizo** cuando la 2.0 retiró `detraccion.estado`.

### Añadido

- **`aplicaciones.pendiente_de`**, que devuelve `{total, aplicado, pendiente, moneda, vence, en_otra_moneda}`.
  Tercer uso del patrón derivado, detrás del `rol` (10.0) y de `detracciones.estado_de` (2.0).
- **`aplicaciones.aplicado_por_documento`**: la suma, agrupada por documento **y por moneda**, de las aplicaciones
  **confirmadas**. Una `propuesto` no entra, y ahí es donde «`conciliar` propone y nunca confirma» deja de ser
  doctrina. Ninguna clave suma dos monedas, igual que `resumen` desde la 3.4.0.
- **`aplicaciones.hasta`**: las aplicaciones hechas hasta un corte **que pone quien llama**. Vive aparte porque es
  lo único que necesita una fecha, y así lo que depende del calendario queda a la vista.
- **`api.estado_de_cuenta(documento, partidas_previas=None, corte=None)`**, en la tabla de operaciones, así que
  sale sola por las tres puertas: `POST /v1/estado_de_cuenta` con su esquema en OpenConta, y la herramienta
  decimoséptima del MCP. Devuelve `documentos`, `por_contraparte` y `avisos`.
- **`preparacion.partidas_previas_de`** con su tope, `MAXIMO_PARTIDAS_PREVIAS`, **más bajo** que el de las claves
  previas a propósito: una clave previa es una comparación y una partida abierta es un saldo, y nadie lleva cien
  mil facturas abiertas. Dos partidas del mismo comprobante **se rechazan**: la segunda taparía a la primera y
  esconderían un saldo.
- **Cuatro avisos que dicen lo que no se pudo o no se contó**, en vez de callarlo:
  `PARTIDA_PREVIA_NO_DECLARADA`, `APLICACIONES_PROPUESTAS_NO_CONTADAS`, `APLICACIONES_POSTERIORES_AL_CORTE` y
  `APLICADO_EN_OTRA_MONEDA`.
- **`tests/test_estado_de_cuenta.py`**, con 29 casos. **Uno es el que de verdad protege la decisión**:
  `test_la_respuesta_no_trae_NINGUNA_columna_de_estado` recorre la respuesta buscando `estado`, `pagado`,
  `por_cobrar` y cinco más, y se pone rojo si alguien los añade.

### Cómo se cruzan los meses sin guardar nada

El libro del motor es mensual y una factura de enero pagada en marzo vive en dos documentos. **No hacía falta
romper eso**: el molde ya existía en `claves_previas` —lo anotado en otros periodos, que llega como argumento— y
`partidas_previas` lo repite. Un libro a la vez, sin estado guardado y sin reloj. Funciona porque
`Comprobante.clave` **no lleva el periodo a propósito**, y las partidas previas se reconocen con la misma
normalización: «00000123» es «123».

Y la decisión que más se nota en el informe: **un pago a un comprobante que no viaja en el documento sale igual**,
marcado `de_otro_periodo`, con su total en blanco si no se declaró su partida y con el aviso que dice por qué.
Callarlo habría hecho desaparecer el pago del estado de cuenta, que es lo peor que podía pasar.

### Lo que esta versión NO hace

- **No calcula tramos de antigüedad.** 30/60/90 es una convención de gestión sin norma detrás: la operación da los
  `dias` contra el vencimiento y los reparte quien los tenga.
- **No calcula los días en el núcleo**: `pendiente_de` devuelve `vence`, y el corte vive solo en la operación,
  porque la fecha la pone quien llama (regla 4).
- **No convierte monedas** ni resta lo aplicado en otra: se informa en `en_otra_moneda`.
- **No recorta un sobrepago a cero.** Un pendiente negativo es un hecho, y esconderlo quitaría la señal de que
  algo está mal.
- **No deriva el saldo de un proveedor como fuente.** `por_contraparte` es una **suma de pendientes derivados**, y
  por eso vive en la api y no en el núcleo: un saldo de proveedor en cero no significa que todas sus facturas
  estén pagadas —una sobrepagada y una impaga se netean—, que es la diferencia entre un estado de cuenta por
  partida abierta y uno de saldo arrastrado.
- **No escribe `conciliar`** (D3). Con el sustantivo y el saldo ya definidos, lo que le falta siguen siendo dos
  archivos reales.

## [12.3.0] — 2026-10-12 · con `open-accounting` 3.3

**El sustantivo que faltaba: `aplicaciones[]`.** Hasta hoy los tres libros del motor eran islas —`libro.tipo` vale
`compra`, `venta` o `tesoreria`— y lo único que los unía era `movimiento.referencias`, que va en una sola
dirección y cuyo importe es opcional. Con eso no se puede contestar si una factura está por cobrar o cobrada.

Es la segunda de las tres versiones del trabajo del 12-oct-2026: la 12.2 guardó el pago esperado, esta trae el
registro de la aplicación, y la siguiente deriva el pendiente.

**Ninguna salida se mueve.** `aplicaciones` es un bloque de **entrada**: los cuatro snapshots de celdas y el del
documento quedan como estaban, y de este último solo cambia el sello de la versión.

### El estándar · `open-accounting` 3.3

**Aditivo: entra un bloque opcional y no sale nada.** Un documento 3.2 sigue valiendo tal cual, así que no hay
nada que migrar.

**`aplicaciones[]`** ([enmienda 0031](estandar/enmiendas/0031-la-aplicacion-de-un-pago-a-un-documento.md)): cuánto
de una cosa cancela otra. Seis campos, todos obligatorios —`de`, `a`, `importe`, `moneda`, `fecha` y `origen`—, y
cada uno por su razón.

**Es un registro aparte y N a N**, que es lo que hacen los ocho sistemas comparados sin una excepción: un pago
cancela varias facturas y una factura la cancelan varios pagos. **Tres pagos para una factura son tres
aplicaciones, y el tercero no es especial** — nadie guarda que esté cerrada, porque el saldo se deriva de la suma.

**Por qué un bloque nuevo y no estirar `referencias`**, que es la pregunta que decide la forma: `referencias` dice
lo que **afirma el papel**; una aplicación dice lo que alguien **decidió aplicar, y por cuánto**. Es el mismo corte
que el estándar ya hizo dos veces, entre `movimiento` y `imputaciones_de_movimientos` (enmiendas 0025 y 0027).
Dicho en una línea: **`aplicaciones` es a `referencias` lo que `imputaciones_de_movimientos` es a `movimiento`.**

**`origen` convierte la doctrina en una regla comprobable.** `declarado` lo afirma el papel, `manual` lo decidió
una persona, `propuesto` lo propuso una conciliación y nadie lo ha confirmado. Y la regla: **una `propuesto` no
cuenta para ningún saldo** (`Aplicacion.cuenta_para_el_saldo`). Así «`conciliar` propone y nunca confirma» deja de
ser un docstring repetido en seis sitios y pasa a ser algo que un test puede poner en rojo — y **le da a D3 su
tipo de salida** sin que haya que inventarlo el día que llegue.

**Cubre los tres enlaces y no solo uno.** En `de` cabe lo que paga —un `movimiento` o un `comprobante`, que es
como entra **una nota de crédito contra la factura que anula**, el enlace que hasta hoy había que marcar a mano
con `anulada_por_nota` porque «solo la nota apunta hacia atrás»— y en `a` lo que se cancela: un `comprobante` o un
`tributo`.

**Y funciona entre meses**, que es lo que hace falta de verdad: una factura de enero pagada en marzo se nombra
desde el documento de marzo, porque `Comprobante.clave` no lleva el periodo a propósito. De ahí la decisión que
más se nota: **lo que una aplicación nombra NO tiene que viajar en el documento**, así que su presencia se **avisa
y no se exige** (`aplicaciones.sin_documento_declarado`), con el mismo trato que
`CUENTA_BANCARIA_SIN_IDENTIFICADOR`.

### Añadido

- **`contaperu/aplicaciones.py`**, en el núcleo. **Núcleo y no pipeline** por lo mismo que `contable`: lo que
  decide si una factura está pagada no puede mirar un destino, y la capa es lo que lo garantiza
  (`tests/test_capas.py`). Y **no es peruano**: «cuánto de esto cancela aquello» no lo discute ninguna
  jurisdicción. Trae `Aplicacion`, `Extremo`, `leer`, `sin_documento_declarado` y los catálogos de origen y clase.
- **Las claves con que se nombra un comprobante o un tributo se toman de `tesoreria.referencias`** en vez de
  volver a escribirlas, y un test lo ancla: son la misma forma de nombrar lo mismo, y dos listas separadas se
  habrían separado.
- **`preparacion.aplicaciones_de`** con su tope, `MAXIMO_APLICACIONES`, que **dobla el de los movimientos**: un
  pago que cancela diez facturas son diez aplicaciones, y un mes puede traer las de varios meses anteriores.
- **`tests/test_aplicaciones.py`**, con 53 casos, y **once de conformidad**. Dos de ellos son los que más
  protegen: comprueban que **el esquema publicado y el motor admiten las mismas clases en cada cara y las mismas
  claves por clase**. Es la lección de la 3.0 con `referencia_de_pago`, donde las claves vivían solo en Python y
  un validador que usara el JSON publicado aceptaba lo que el motor rechaza.

### Lo que esta versión NO hace

- **No suma nada.** Derivar el pendiente de un comprobante es la 12.4: aquí se cierra que el documento **pueda
  decirlo**.
- **No escribe `conciliar`** (D3), que sigue esperando dos archivos reales. Esta versión define el **sustantivo**,
  no el verbo.
- **No retira `movimiento.referencias`**, que siguen siendo lo que el papel afirma y la fuente de la que `conciliar`
  partirá.
- **No admite `libre` ni `cuenta_propia`** como extremos, aunque sí sean clases de `referencia_de_pago`: una
  aplicación reduce un saldo, y contra un texto libre no se deriva nada.
- **No lleva glosa ni `id_externo` propio**, y los dos por el mismo motivo: serían claves que nadie lee, que es lo
  que el contrato de drivers paró con `sub_diario_bancos`.
- **No convierte monedas.** Dos aplicaciones en monedas distintas sobre el mismo comprobante no se suman.

## [12.2.0] — 2026-10-12 · con `open-accounting` 3.2

**La norma obliga a declarar las cuotas de una factura al crédito, el lector las veía y tiraba todos sus
importes.** Sale de la pregunta de John del 12-oct-2026 —cómo se interconectan compras, ventas y tesorería, y de
dónde sale que una factura esté por cobrar o cobrada— y de la investigación que la contestó, el cuarto escalón de
`REFERENCIAS.md`. Es la primera de las tres versiones de ese trabajo: esta guarda **el pago esperado**, la
siguiente el registro de la aplicación, y la tercera el pendiente derivado.

**Ninguna salida contable se mueve.** Los cuatro snapshots de celdas —CONCAR y CONTASIS, filas y formato— quedan
intactos, y la huella de un asiento no cambia: un vencimiento no mueve ninguna cuenta, y hay un caso que lo fija.

### El estándar · `open-accounting` 3.2

**Aditivo: entran dos campos del comprobante y no sale nada.** Un documento 3.1 sigue valiendo tal cual, así que
no hay nada que migrar.

**`cuotas` y `monto_pendiente`** ([enmienda 0030](estandar/enmiendas/0030-las-cuotas-de-una-factura-al-credito.md)),
que la **RS 000193-2020/SUNAT** obliga a consignar en una factura al crédito desde el 01-09-2021: la fecha y el
**importe** de cada cuota, y el monto neto pendiente de pago.

Lo que lo convierte en un hueco y no en una mejora es lo que faltaba sin ellos:

- **La antigüedad se calcula por cuota vencida**, no por la última fecha del documento. Hasta hoy una factura a
  tres cuotas y una a una sola, con el mismo vencimiento final, daban **documentos indistinguibles**.
- **El monto pendiente no es el total.** La norma lo define sin las retenciones ni las detracciones, así que es lo
  que de verdad se le va a cobrar a la contraparte — y el motor solo tenía el total.
- **Es el pago esperado**, que es de lo que depende la conciliación automática: en ISO 20022 hay que pedírselo al
  banco, que suele truncarlo; aquí viene en el documento. Un cargo por el importe exacto de la cuota 2 en su fecha
  de vencimiento no es la misma conjetura que «3 500 contra una factura de 3 500».

**Y la prueba de que el motor ya sabía que estos tres datos existen estaba dentro**: el motivo **13** del Catálogo
09 —«Corrección del monto neto pendiente de pago y/o la(s) fechas(s) de vencimiento… y/o los montos
correspondientes a cada cuota»— lleva cargado en `datos/sunat/catalogos.json` con **esta misma resolución** como
fuente. El estándar transportaba el código de un motivo que corrige tres datos que el estándar no guardaba.

### Corregido

- **El lector del XML dejó de tirar los importes.** `cac:PaymentTerms` con `PaymentMeansID` = `Cuota001` ya se
  recorría desde que existe `condicion_pago`, y de cada cuota se guardaba **solo la fecha**; el `cbc:Amount` de
  cada una y el del término `Credito` —el monto neto pendiente— se descartaban. Las fechas acababan en
  `datos_originales.cuotas`, que es transporte sin interpretar: el motor no las entendía, las llevaba.
- **`fecha_vencimiento` no cambia**: sigue siendo la mayor de las fechas de las cuotas, y un caso lo fija junto con
  que las cuotas viajen **en el orden del documento**, que no tiene que ser el de sus fechas.

### Añadido

- **`Comprobante.cuotas` y `Comprobante.monto_pendiente`**, los dos en `CAMPOS_DEL_DOCUMENTO` porque los declara el
  papel. Los valores de una cuota van en texto, como los de `detraccion`, y **una clave que no es suya se rechaza
  nombrándola**: el lector no puede ser más laxo que el esquema publicado, que ya rechaza por su
  `additionalProperties: false`. `fecha` e `importe` son obligatorios dentro de cada cuota.
- **Los dos campos en la `Cabecera` del índice**, porque la cabecera lleva TODOS los hechos: sin ellos, el
  documento que escribe un driver del estándar no podría volver a entrar al motor con lo que el papel declaraba,
  que es la lección de la 3.9. Lo destapó `tests/test_cabecera.py`, que compara la cabecera contra el esquema
  publicado y no contra una lista escrita a mano — la regla funcionando.
- **`como_comprobante()` cuenta la lista vacía entre lo vacío.** Un comprobante al contado no declara cuotas, y
  escribir `"cuotas": []` diría «no tiene ninguna» donde lo cierto es «el documento no habla de eso». Es la
  tercera clase de vacío del método, detrás de la cadena y del diccionario.
- **`tests/test_cuotas.py`**, con 25 casos: la lectura entera, la regresión de las tres cuotas, que el motor **no
  deduce** el monto pendiente restándole al total, que nulo no es cero, la ida y la vuelta completa, los rechazos
  del modelo y del esquema, y que la huella del asiento no se mueve. Más **seis casos de conformidad**.

### Cambiado · aditivo

- **`revisar` devuelve dos claves más** por comprobante, `cuotas` y `monto_pendiente`, como ya devolvía todos los
  campos vacíos (`tipo_cambio: null`, `valor_no_gravado: null`, `datos_originales: {}`). Es aditivo y es lo que la
  12.x promete: pueden llegar claves nuevas en las respuestas, nunca irse.
- **`datos_originales.cuotas` queda redundante** —trae lo mismo con menos información, solo las fechas— y **se
  mantiene durante toda la 12.x** para no romper a quien lo esté leyendo. Su retiro se decide en la 13.0.
- **El hito J5 dejó de apartar un número del estándar.** Tuvo reservada la 3.1, se la llevó la glosa de un
  movimiento en la 12.0, reservó la 3.2 y se la lleva esta versión. Ahora dice «la siguiente menor libre»: un hito
  que espera un cliente real fuera del Perú no puede apartar una menor que el estándar necesita antes.

### La investigación que lo respalda

**`REFERENCIAS.md` gana su cuarto escalón** (12-oct-2026): **la aplicación de un pago a un documento**, comparada
en ocho sistemas —Odoo, ERPNext, SAP, GnuCash, SAF-T, Codat, Merge e ISO 20022—. Cierra la mitad que importaba del
hueco que ese documento declaraba entero, y contesta la pregunta que llevaba dentro: **nadie separa «lo que el
papel dice que cancela» de «lo que alguien decidió imputar»**, y el que más se acerca es Odoo con su *In payment*
frente a *Paid*, que son dos grados de hecho y no un hecho frente a una conjetura.

De ahí salen cuatro reglas que ordenan lo que viene: la aplicación es un registro aparte con su importe y N a N;
vive a nivel de línea; **el saldo se deriva de la suma y no se guarda**; y un pago parcial admite dos tratamientos.
Y dos correcciones a lo que se venía repitiendo: la cuenta transitoria de Odoo **es configuración opcional** y no
su mecanismo central —lo que refuerza su descarte en vez de contradecirlo—, y un marcador de estado al lado del
número se desincroniza, medido en Odoo dos veces. Es el mismo argumento con que la 2.0 retiró `detraccion.estado`.

## [12.1.0] — 2026-10-11

**Una cuenta bancaria sin número ni CCI vale para registrar, y hasta hoy se rechazaba.** Lo destapó John
integrándolo, y lo delataba la propia clase: el docstring de `CuentaBancaria` dice que lo mínimo es *«de
quién es la cuenta, en qué moneda, y con qué cuenta contable se asienta»* y el código exigía **además** un
identificador. **Ninguna prueba lo tocaba**, y por eso la contradicción sobrevivió desde la 8.2.

**Ninguna salida se mueve** y el estándar no cambia: sigue en 3.1.

### Cambiado · aditivo

- **`CuentaBancaria` ya no exige `numero` ni `cci`.** Los dos enunciados eran ciertos, para cosas distintas:
  para **registrar** un pago y **asentarlo** basta lo que dice el docstring —la 104 sale de la cuenta y la
  contrapartida de la imputación—; el número y el CCI hacen falta para **casar** la cuenta con un archivo del
  banco, que es conciliar (**D3**, que no existe todavía). Rechazar por adelantado un dato que solo necesita
  un paso que nadie puede dar aún obligaba a **inventarse un número** para poder declarar una cuenta, que es
  justo lo que un contrato no debe forzar.
- **Acepta más y no rompe a nadie**: lo que antes entraba sigue entrando igual.

### Añadido

- **`CUENTA_BANCARIA_SIN_IDENTIFICADOR`** en `validar_cuentas_bancarias`, con el mismo trato que
  `CUENTA_BANCARIA_SIN_CUENTA_CONTABLE`: **lo que impide un paso POSTERIOR se dice, no se para**. Dice qué es
  lo que no se podrá hacer —casarla con un archivo del banco— en vez de impedir lo que sí se puede.
- **Los dos casos que faltaban**: el que acepta la cuenta mínima y comprueba su aviso, y su gemelo, que fija
  lo que SÍ sigue parando —sin `id` no hay con qué nombrarla, un CCI de diecinueve dígitos es uno mal copiado
  y una moneda fuera del catálogo no se asienta en ninguna parte—. El primero se vio caer con el rechazo
  puesto otra vez.

## [12.0.1] — 2026-10-11

**Tres funciones leían con `getattr` lo que puede llegar como diccionario, y la peor fallaba hacia el
resultado exacto que su enmienda existe para evitar.** Sale de la revisión de consistencias que pidió John el
11-oct-2026, y de las siete cosas que miró, cuatro salieron limpias: el vocabulario frente al esquema (siete
constantes, valor a valor), las seis excepciones (todas se lanzan, todas con su `clave`), y la coherencia con
`modelo`, `catalogos` y `tributos` — ni un catálogo duplicado, ni una normalización reimplementada.

**Ninguna salida se mueve** y el estándar no cambia: sigue en 3.1.

### Corregido

- **`glosa_de_movimiento` descartaba en silencio la glosa de una imputación en forma de diccionario**, y
  devolvía en su lugar el texto crudo del banco — literalmente el «TRANSFERENCIA A CUENTAS DE TERCEROS» que la
  [enmienda 0029](estandar/enmiendas/0029-la-glosa-de-un-movimiento.md) existe para evitar—. Con el movimiento
  en forma de diccionario devolvía cadena vacía, rompiendo su promesa de que **ninguna línea sale sin glosa**.
  Las dos veces sin levantar nada. Y la incoherencia estaba en el mismo archivo: `efecto_de`, veinte líneas más
  abajo, **sí** normalizaba su imputación. La misma clase de argumento no puede tener dos tratos en la misma
  función.
- **`efecto_de` levantaba `AttributeError` con un movimiento en forma de diccionario** — sin `clave`, o sea
  fuera del contrato de errores que la puerta HTTP traduce. Ahora lo normaliza, que es lo que hace falta:
  `efecto` es una propiedad derivada y no un campo que se lea.
- **`leer_imputaciones` rechazaba movimientos en forma de diccionario con un mensaje falso**: «habla de
  movimientos que no están», y estaban. Un diagnóstico que acusa en falso es peor que uno que calla, porque
  manda a buscar el error donde no está. Su `importe` también se leía así, de modo que el tope que `exigir_que_sume`
  defiende viajaba en `None`.
- **El contrato publicado del maestro de cuentas seguía en `PEN|USD`** mientras la 12.0.0 abrió
  `tesoreria.MONEDAS` a las diez del Anexo 1 de la RS 112-2021. Un ERP que validara contra el contrato rechazaba
  una cuenta en euros que el motor acepta. **Es el mismo defecto que la 11.0.1 acababa de arreglar** en
  `tesoreria.schema.json`, reintroducido en sentido inverso una versión después — y lo sostenía un test que
  afirmaba el valor equivocado, así que el único guardián que lo tocaba garantizaba que siguiera mal. Ahora el
  test compara contra `tesoreria.MONEDAS`: un literal ahí no lo habría cazado nunca, porque el literal **era** el
  defecto.
- **La superficie MCP anunciaba `EXTRACTO_NO_CUADRA`**, que esta misma 12.0 había renombrado a
  `SALDO_FINAL_DECLARADO_NO_COINCIDE` cambiándole además el significado, y **no mencionaba el nuevo**: un agente
  esperaba un código que no llega y no conocía el que sí. Las descripciones de la moneda seguían diciendo «PEN o
  USD».

### Añadido

- **Un guardián que contrasta los códigos que el motor emite con los que su superficie MCP publica**
  (`test_la_superficie_mcp_no_anuncia_un_codigo_que_nadie_emite`). Es lo que faltaba de verdad: nada comparaba
  las dos listas, y el snapshot del MCP **congelaba** el texto caducado, de modo que el único test que lo tocaba
  garantizaba que no cambiara. Mira en un solo sentido a propósito — un código citado tiene que emitirse, pero
  una descripción no está obligada a enumerar los suyos—.
- **Los tres casos de entrada en forma de diccionario** que no existían, y por los que los tres defectos de
  arriba estaban vivos: la batería construía objetos en todas sus ramas.

## [12.0.0] — 2026-10-11 · con `open-accounting` 3.1

**El motor juzga lo que recibe y no opina sobre cómo se leyó.** Es la regla que ordena esta versión, y sale de
cuatro inconsistencias que John encontró revisando tesorería el 11-oct-2026, más una quinta que apareció
**integrando** — que es la que más dice de las cinco, porque no la habría encontrado ninguna batería.

**Ninguna salida se mueve.** Los cuatro snapshots de celdas —CONCAR y CONTASIS, filas y formato— quedan
intactos; del documento congelado solo cambia el sello de la versión.

### El estándar · `open-accounting` 3.1

**Aditivo: entra `glosa` y no sale nada.** Un documento 3.0 sigue valiendo tal cual, así que no hay nada que
migrar.

**La glosa que se escribe en el libro**, en `imputaciones_de_movimientos` y en cada parte del reparto
([enmienda 0029](estandar/enmiendas/0029-la-glosa-de-un-movimiento.md)). Es de John, integrando: *«en movimiento
no existe la variable "glosa", y esto es importante para los libros»*. Tenía razón, y eso **falsifica lo que la
11.0.0 escribió de sí misma** —«el contrato del dinero queda cerrado: un ERP ya puede decir **todo** lo que el
motor necesitará para asentarlos»—. No podía decir esto, y lo piden los cuatro destinos: el campo 16 del Diario
5.1 del PLE, las **dos** de CONCAR (principal a 40, detalle a 30) y las de CONTASIS y STARSOFT.

Va en la imputación y no en el movimiento por tres razones, y la tercera decide: es una **decisión** y no un
hecho del papel; `movimiento.descripcion` ya es otra cosa —el texto del banco, que además entra en la clave de
deduplicación—; y **un cargo que paga tres facturas necesita tres glosas**, que es exactamente la distinción que
CONCAR hace entre su «Glosa Principal» y su «Glosa Detalle». En el movimiento no cabrían tres.

`tesoreria.glosa_de_movimiento` recorre el respaldo —parte → imputación → descripción → nombre de la
contraparte— para que **ninguna línea salga sin glosa**, igual que `asiento.glosa_de` hace con un comprobante. En
mayúsculas y **sin cortar**: el largo lo decide cada destino.

**Y una regla de modelado que faltaba por escrito**
([enmienda 0028](estandar/enmiendas/0028-un-cargo-del-banco-es-su-propio-movimiento.md)): **un cargo del banco es
su propio movimiento**. Una comisión, los portes o el mantenimiento no tienen campo y no les hace falta — llegan
como un item más, con su propia imputación. Eso resuelve una asimetría que nadie había nombrado: no le falta un
campo a la comisión, **le sobra uno al ITF**. `movimiento.itf` se queda porque hay bancos que lo descuentan sin
darle fila (BBVA lo pone en una columna), y entonces no hay movimiento que lo represente; su retiro se revisa
junto con `saldo`, cuando llegue el primer lector de banco real.

### Cambiado · rompe

- **`revisar_tesoreria` deja de devolver `cuadre`** y de aceptar `saldos_iniciales`. El motivo, medido: la cadena
  de saldos corridos devolvía **`cuadra: true` sin haber mirado nada** cuando ninguna línea traía `saldo` —y con
  una línea inventada en medio, también—, que es el caso de **todo** ERP que manda operaciones estructuradas. Lo
  dijo John así: *«el cuadre de saldos no garantiza nada, y además no todos tienen eso»*. Un verde que no
  significa nada es peor que ningún control.
- **La cadena no se pierde**: sigue publicada en `tesoreria.cuadra`, para quien parsea un extracto y tiene
  columna de saldo. Ahí sí vale, y su docstring dice ahora la trampa. Lo que cambia es dónde se llama: **donde se
  hace el parseo**, que no es la api.
- **Lo que sí se comprueba es lo que el banco declaró** contra lo que llegó: los dos totales de la cabecera
  (`TOTAL_DECLARADO_NO_COINCIDE`) y su saldo final contra la aritmética de esos mismos números
  (`SALDO_FINAL_DECLARADO_NO_COINCIDE`, que sustituye a `EXTRACTO_NO_CUADRA`). **No puede pasar en vacío**, porque
  solo corre si la cabecera dice algo, y caza lo que una cadena no caza: una línea entera perdida.
- **Una cuenta bancaria se valida contra el catálogo ISO** y no contra una lista escrita a mano. Era
  `("PEN","USD")`, **más estrecho que el catálogo del propio repositorio** —rechazaba una cuenta en euros aunque
  `EUR` esté publicado con su fuente—. Ahora son las diez del Anexo 1 de la RS 112-2021, y añadir una es añadirla
  al catálogo.

### Añadido

- **`totales_por_cuenta`** en la respuesta: cuántos movimientos, cargos, abonos, ITF y la cuenta contable de cada
  cuenta. **Es un resumen y no un control**, y el nombre lo dice.
- **`tesoreria.efecto_de(movimiento, imputacion)`**, que produce el tercer efecto del catálogo. Lo preguntó John:
  `transferencia` no estaba en `EFECTOS_DE_UN_MOVIMIENTO` —y hace bien, porque una línea sola no puede saber que
  es la mitad de un traspaso— pero **nada en el motor lo producía nunca**: el catálogo publicaba tres efectos y
  solo dos tenían emisor. Sirve para excluir los traspasos de un estado de flujos, que es lo que pide la NIC 7
  §9. Su test recorre el catálogo entero y exige que **cada valor tenga quien lo emita**.
- **El alias de la moneda en CONTASIS es configuración** (`monedas_codigo`), como ya lo era en CONCAR: estaba
  congelado en el driver, así que una instalación que escribiera otra letra no podía decirlo. Los valores de
  fábrica son los de su plantilla, y por eso su snapshot no se mueve.

### Corregido

- **La puerta de versión del estándar comparaba igualdad exacta**, así que la primera menor habría **rechazado
  todos los documentos de su mayor**. Una menor es aditiva por definición: un 3.0 es un 3.1 que no usa lo nuevo.
  Ahora compara la mayor. No se había visto porque el estándar solo había tenido mayores (0.3, 1.0, 2.0, 3.0); la
  3.1 es la primera menor y lo encontró. Su mensaje, además, seguía hablando solo del salto de la 1.0 a la 2.0.
- **El esquema publicado fijaba su versión con un `const`**, con el mismo efecto sobre quien valide con el JSON:
  pasa a un patrón de su mayor.
- **Un `saldo` o un `itf` que llegaban como cadena vacía** se quedaban dentro tal cual y hacían reventar a
  `cuadra()` con un `TypeError`. Mandar la clave vacía es lo normal en un ERP que serializa su tabla. Vacío es
  `None`, que es la forma que `Extracto` ya tenía bien.

### Cómo migrar

1. **`revisar_tesoreria(documento, cuentas)`**: quita el argumento `saldos_iniciales` y declara esos saldos en el
   bloque `extractos[]` del documento, que es la única vía ahora.
2. **La clave `cuadre` de la respuesta ya no está.** Si la usabas para enseñar un cuadre, mira `avisos`: lo que
   de verdad se comprobaba era contra la cabecera, y eso sigue. Y si parseas extractos, llama tú a
   `tesoreria.cuadra(movimientos, saldo_inicial=…, saldo_final=…)` con los valores de tu cabecera —**mirando
   cuántas líneas traían `saldo`** antes de creerte el verde—.
3. **El aviso `EXTRACTO_NO_CUADRA` se llama ahora `SALDO_FINAL_DECLARADO_NO_COINCIDE`** y dice otra cosa: el
   total declarado contra la aritmética, no la cadena línea a línea.
4. **Nada del documento cambia.** El estándar 3.1 es aditivo y un documento 3.0 vale igual.

## [11.0.1] — 2026-10-11

**Lo que `/v1/tesoreria` dice de sí misma se había quedado en la 9.1.** Ninguna línea de comportamiento cambia:
las mismas firmas, las mismas respuestas, los dos snapshots de celdas intactos. Lo que estaba mal era lo que el
motor **publica** sobre esa operación, y una parte no era prosa.

### Corregido

- **El esquema de salida exigía una clave que no existe.** `tesoreria.schema.json` llevaba `constancias` en su
  `required`, que la 3.0 del estándar quitó, y nombraba por `numero` lo que la respuesta devuelve como `cual` en
  `sin_atribuir` y en `de_lectura_asistida`. Resultado medible: **toda** respuesta real fallaba al validarse
  contra el contrato que el propio motor publica. Afecta a quien valide por OpenConta; el MCP no, porque no
  declara `outputSchema` —y eso es lo que impidió que se notara antes—.
- **La descripción de la operación**, que OpenConta publica y un agente lee por el MCP, seguía prometiendo «los
  movimientos de las cuentas **y las constancias de los pagos**» y explicaba el saldo inicial como si la vía
  principal siguiera siendo el argumento `saldos_iniciales`. Ahora dice lo que la versión hizo: una sola entrada,
  `extractos[]` para lo que declara el banco, `imputaciones_de_movimientos` para la contrapartida, los cinco
  `origen` y los siete códigos de aviso por su nombre. Dos párrafos del docstring, además, salían sin sangría.
- La misma frase caducada en el tipo de libro `tesoreria` de `estandar/catalogos.json`, en el `README.md` y en
  `validar_cuentas_bancarias`.

### Añadido

- **El guardián que faltaba.** `test_openconta.py` validaba once respuestas reales contra su esquema y
  **tesorería no era una de ellas**: por eso su contrato pudo envejecer dos versiones sin que nada se pusiera
  rojo. Ahora entra, junto con `validar_cuentas_bancarias`, y **con los seis informes exigidos no vacíos** —un
  array vacío valida contra cualquier esquema de item, así que un guardián que no mira dentro es un guardián que
  no puede fallar, que es la trampa que dejó pasar el `numero`—. Tres mutaciones lo ponen rojo.

### Cómo migrar

Nada que adaptar. Si generaste un cliente desde el OpenConta de la 9.1, la 10.0 o la 11.0, ese cliente tiene un
campo `constancias` que nunca llegó con valor y dos campos `numero` que nunca llegaron: regenéralo y desaparecen.

**El tag `open-accounting-3.0` se mueve** con esta versión, porque `estandar/catalogos.json` es uno de los cuatro
ficheros que sirve y su descripción del libro de tesorería cambió. **El estándar no cambia de número**: no se
añadió ni se quitó nada del esquema, solo se corrigió una frase que describía dos entradas donde hay una.

## [11.0.0] — 2026-10-11 · con `open-accounting` 3.0

**Una sola entrada para tesorería, y la contrapartida la pone el ERP.** Con esto el contrato del dinero queda
cerrado: un ERP ya puede registrar los movimientos bancarios de un mes y decir **todo** lo que el motor necesitará
para asentarlos. Lo que falta para que salgan a un sistema contable no es contrato: es el hito D6, y espera la tasa
del ITF con su norma y un archivo del sub-diario de bancos que CONCAR haya aceptado.

**Ninguna salida se mueve.** El Excel de CONCAR y el de CONTASIS quedan celda a celda idénticos y ninguna huella
cambia: esto no toca una línea del camino del comprobante.

### El estándar · `open-accounting` 3.0

**`constancias[]` se funde dentro de `movimientos[]`.** Es de John (11-oct-2026): *«el ERP como producto final
puede recibir una constancia de pago o un estado de cuenta completo del mes, pero al motor solo llegaría como item
de operación… solo debe haber una entrada para tesorería, parecido a los comprobantes que provienen de compra o
venta»*.

Y lo incómodo es que **el motor ya lo afirmaba en dos sitios que la 9.1 no miró**: `modelo.RASGOS.origen` es
**singular** —`venta`→`comprobantes`, `compra`→`comprobantes`, `tesoreria`→`movimientos`—, así que `constancias[]`
era un bloque **huérfano** que no era el origen de ningún libro; y la procedencia de un comprobante **ya era un
campo y no otro bloque**, porque una factura leída de un XML y una leída de una foto son la misma forma con otro
`origen`.

De los tres argumentos con que la enmienda 0024 justificó dos bloques, **dos eran equivocados y el tercero no era
del estándar**:

| Lo que dijo | Qué pasa al mirarlo |
|---|---|
| «Son hechos de testigos distintos» | El testigo es el campo `origen`, que era el patrón del comprobante y no se aplicó aquí |
| «Las cardinalidades no cuadran: un cargo paga un lote de detracciones» | Confunde un uno-a-muchos **dentro** de un item con necesitar dos bloques. Lo resuelve `referencias`, aquí dentro |
| «Los ciclos de vida difieren: una constancia existe semanas antes del extracto» | Eso es de quien integra. **Un movimiento sin `saldo` y sin `referencia` del banco ES** un pago cuyo extracto no ha llegado |

El movimiento gana ocho campos opcionales, y dos decisiones de forma que conviene no rehacer:

- **`constancia` es un campo aparte de `referencia`**, porque los dos existen y son distintos en el caso diario:
  una detracción pagada desde BBVA tiene su `N° OPER` del banco **y** su vóucher del Banco de la Nación. El primero
  es la llave con la que una relectura no duplica; el segundo, el que se escribirá en el
  `detraccion.nro_constancia` del comprobante. Fundirlos obligaría a elegir cuál se pierde.
- **La contraparte lleva los mismos tres nombres que un comprobante** —`contraparte_tipo_doc`, `contraparte_doc`,
  `contraparte_nombre`— en vez de un `beneficiario{}`: CONCAR llena su anexo auxiliar desde `contraparte_doc` y el
  tramo 3 de `kit.rol` decide por ese campo, así que el mismo nombre ahorra una traducción y un segundo
  vocabulario.

Y `origen` lleva **lista propia** —`manual`, `archivo`, `api`, `pdf_texto`, `vision`— y no la del comprobante: un
`xml` o una propuesta del `sire` no son cosas de un banco. Comparte los dos que significan lo mismo, que son los
que marcan lectura asistida. **Lo que dice que algo vino de un extracto no es una etiqueta: es el `saldo`**, que
solo un extracto trae. Es la lección del `rol` aplicada aquí.

### Añadido · `extractos[]`, y un control que estaba escrito y era inalcanzable

La cabecera de cada hoja: saldo anterior, saldo actual y los dos totales, uno por cuenta. Hasta aquí esos saldos
entraban **solo como argumento**, así que un documento de tesorería guardado **no se podía volver a comprobar**.

Y el hueco de verdad: **`tesoreria.cuadra` acepta un `saldo_final` desde la 8.2 y nadie se lo pasaba nunca.** El
segundo control del extracto estaba implementado, probado en su módulo, y era **inalcanzable por la api**.

Vale por sí mismo y no es simetría: una lectura puede pasar la cadena de saldos corridos y fallar el total — si se
pierde la **última** línea del mes, las demás encadenan perfectamente entre sí, que es justo lo que produce un
lector de PDF. Y los dos totales son la tercera comprobación, que caza lo que el saldo final no puede: **un cargo
y un abono perdidos por el mismo importe dejan el saldo igual**.

### Añadido · `imputaciones_de_movimientos`, el `sin_cuenta` del dinero

La decisión que John tomó y que **no tenía dónde ponerse**: `imputaciones` se casa solo por el `id_externo` de un
**comprobante** —hay un `allOf` que lo exige— y `Movimiento.id_externo` existía sin que nadie lo consumiera.

Tres formas de contestar la misma pregunta, y se excluyen: una cuenta sola, un `reparto` cuando un cargo paga tres
facturas, o un `cuenta_propia` que declara un traspaso. **La 104 no sale de aquí**: sale de la cuenta bancaria del
maestro, donde se decidió que viva. Esto pone la otra cara.

**Es un bloque aparte y no una extensión del que ya existe**, por tres razones y la primera es dirimente: el espacio
de llaves colisionaría —un ERP tiene secuencias de id independientes para sus facturas y sus movimientos, así que
`"fila-12"` puede ser las dos cosas—; los campos no son los mismos —la del comprobante lleva `cuenta_tercero`,
`detraccion_codigo` y `anulada_por_nota`, y reusándola un movimiento podría llevarlos **legalmente**—; y el `allOf`
de la raíz obligaría a poner `id_externo` a comprobantes que nadie imputa.

Y desbloquea algo que no se podía decir de ninguna forma: **el traspaso entre cuentas propias**. El efecto
`transferencia` existe porque la **NIC 7 §9** lo excluye de los flujos de efectivo, y `Movimiento.efecto` nunca lo
devuelve —ni lo hará— porque una línea sola no puede saber que es la mitad de un par. `cuenta_propia` lo declara;
la otra vía, `conciliar`, **propone y nunca confirma**.

El reparto suma el importe **exacto y sin tolerancia**, con el ITF fuera, y aquí **bloquea** en vez de reportarse:
`sin_atribuir` existe porque «qué es ese resto lo decide el contador por la imputación», y esto ya **es** la
imputación.

### Arreglado · lo que el esquema no decía y el motor sí

Tres validaciones vivían **solo en Python**, así que un ERP que validara con el JSON publicado aceptaba lo que el
motor rechaza. Dos tenían daño medible:

- **El caso de conformidad «las cuatro clases de referencia, cada una con lo suyo» NO PODÍA FALLAR**, porque el
  esquema no miraba dentro de `datos`. Habría pasado igual con las claves equivocadas. Ahora hay un `if/then` por
  clase y su gemelo negativo.
- **Un `origen: "ocr"` validaba** y dejaba de salir en `de_lectura_asistida`: **lo que leyó un modelo dejaba de
  pedir revisión en silencio**. Ahora el esquema lo rechaza y el modelo también.
- La **moneda** era `string` sin patrón —un `"soles"` valía— y no se contrastaba con nada: una cuenta en dólares
  aceptaba movimientos en soles y nada fallaba. Ahora lleva la forma ISO del comprobante y el motor avisa del par.

Y el **maestro de cuentas queda tipado en la ENTRADA de la api**, donde decía `{"type": "object"}`: el CCI de veinte
dígitos y el `PEN|USD` vivían solo en Python y en el esquema de *salida*.

### Arreglado · cuatro afirmaciones de los documentos

- **La pregunta abierta de `modelo/libro.py` quedó contestada: el 42 de un pago a proveedor es `tercero`.** Cuatro
  argumentos, tres comprobables — el catálogo define `tercero` como «la cuenta del total»; define `contrapartida`
  como «la otra cara de un hecho que **no se le debe a nadie**», y un 42 se le debe a alguien; CONCAR llena su anexo
  auxiliar desde esa línea y `CENTRO_EN_ANEXO` ya está cableado a `tercero`; y es derivable. De ahí la corrección:
  **`contrapartida` no es vocabulario de tesorería**, su caso es el diario que un ERP produce (B13).
- **`INTEGRAR.md` no mencionaba el dinero en absoluto**, siendo el documento que le dice a un ERP cómo integrar.
  Entra su sección, con el ejemplo que la batería ejecuta. Y su «la imputación tiene cuatro campos» eran seis.
- **`HOJA-DE-RUTA.md` decía «Qué hay hoy. Nada de banco»**, caducado desde la 8.2.
- **`REFERENCIAS.md` tenía CERO sobre el banco** y tampoco lo declaraba como hueco, siendo el documento que dice de
  sí mismo «lo que no está aquí no se ha mirado». El conocimiento de camt.053, del tag 61 de un MT940 y de la NIC 7
  §9 existía en comentarios del código: sube a su casa, con los dos huecos que quedan declarados.

### Cómo migrar

Está todo en [`estandar/MIGRAR-A-3.0.md`](estandar/MIGRAR-A-3.0.md), y es corto: **la traducción es mecánica y nada
se pierde**. Un bloque que se va con su tabla campo a campo, un único campo que hay que **añadir** —el `sentido`,
que para una constancia es siempre `cargo` si era un pago—, el `$def` `referencia_de_constancia` renombrado a
`referencia_de_pago`, y dos bloques nuevos que son opcionales.

**Si produces documentos con el motor, nada.** `contaperu.api` no cambia ninguna firma; lo que cambia es la
respuesta de `revisar_tesoreria`, que pierde la clave `constancias`, nombra sus dos informes por `cual` en vez de
por `numero`, y gana `imputados`, `sin_imputar`, `transferencias_declaradas` y `saldo_final_declarado`.

**Y lo que se pudo hacer limpio, con su razón:** `constancias[]` salió el 10-oct-2026, nadie de fuera produce
documentos con él y la aplicación no lo consume. Es la regla de John del 18-sep-2026, la que permitió que la 1.0 no
leyera la 0.3: *«como todavía ningún ERP no lo usa, puedes hacer la limpieza para que esté bien»*.

---

## [10.0.0] — 2026-10-11 · con `open-accounting` 2.0

**El estándar deja de llevar lo que nadie escribía, y el paquete deja de llevar el andamio.** Cuatro claves salen
del documento y tres mecanismos salen del código. No entra ningún campo: **la 2.0 solo quita**, y por eso migrar es
un borrado y no una traducción (`estandar/MIGRAR-A-2.0.md`).

De dónde sale (John, 10-oct-2026): el núcleo se está volviendo **la base de un ERP**, y de ahí un principio — *lo
que existe para los sistemas de destino no puede vivir en el núcleo* — y una decisión: aprovechar la mayor para
borrar lo que existía solo para no romper el pasado.

**Ninguna salida se mueve.** El Excel de CONCAR y el de CONTASIS quedan **celda a celda idénticos** —comprobado
byte a byte contra el commit anterior a la tanda— y los tres meses caracterizados no mueven un importe. Ninguna
huella cambia. Lo que un consumidor tiene que adaptar está en «Cómo migrar», al final.

**Sale sin su pre-release** (John, 11-oct-2026), que es una excepción a la regla de este repositorio y se dice como
tal. El tag `v10.0.0rc1` llegó a empujarse y su release **falló antes de publicar nada** —la etiqueta de una `rc`
exige que `_version.py` diga `10.0.0rc1`—, y de ahí se decidió ir directo a la final. Lo que la `rc` habría
cazado, dicho aquí para que no se descubra en producción: **la aplicación llama a `por_cuenta(lineas)` sin el
libro**, así que su columna `roles` sale vacía hasta que le pase el tipo —que ya tiene a mano— y su
`test_puertas_del_motor.py` busca `_obsoleto import reexportar`, que ya no existe, de modo que ese barrido se
queda vacío en vez de rojo. Las dos cosas son de su lado y están en «Cómo migrar».

### El estándar · `open-accounting` 2.0

**El `rol` de una línea sale del esquema**, y no se sustituye por nada: se **deriva** de lo que la línea trae. El
bloque tipado identifica el impuesto, la retención y la detracción —que es la lógica de SAF-T—, el sentido dice
cuál es la contraparte, y `contraparte_doc` separa el hecho de un recorte. La regla vive en
`drivers/kit/rol.py` desde la 9.2 y es lo único que lo leía.

Lo que lo decidió fue mirar qué hacen los demás: **ningún estándar abierto del asiento tiene un campo de rol**.
XBRL GL usa cuenta, tipo de documento y D/H; SAF-T distingue la línea por los datos que trae
(`CustomerID`/`SupplierID`, `TaxInformation`); Beancount y hledger llevan cuenta e importe con signo. El único
precedente es Odoo, y **parte el vocabulario en dos** según si el asiento viene de una factura
(`product`/`tax`/`payment_term`) o de un pago (`liquidity`/`counterpart`/`writeoff`).

Con el campo se van **los tres `obsoletos` del catálogo `roles`** —`igv`, `retencion_4ta` y `detraccion_tercero`,
los nombres que la 5.0 renombró—. Es la única excepción que este estándar ha hecho a «un valor obsoleto no
desaparece nunca», y la razón vale más que el caso, así que queda escrita: **un valor obsoleto sobrevive mientras
exista la clave donde se guardaba.** El catálogo se queda, con sus ocho valores vigentes, y ahora describe el
vocabulario de la derivación y no una clave del documento.

**Y las otras tres claves, que la 4.0 dejó a medias.** Aquella versión decidió que la línea no llevara el
vocabulario de un ERP y retiró lo que el motor escribía **dejando los campos declarados**, lo que dejó tres
promesas sin dueño durante tres mayores:

- **`linea.documento.tipo` y `linea.referencia.tipo`** — la sigla con que cada ERP nombra un documento. El motor las
  escribe en **cero** de las líneas de una factura, una compra con detracción o una nota de crédito; el único que
  las escribía era el LECTOR de CONCAR, para conservar la sigla literal del archivo. Y eso dejó de hacer falta en
  la 9.2, que reconoce la fila de la detracción por su bloque y reconstruye su columna R de la configuración: esa
  `DR` era la única sigla fuera de la Tabla 10 y era toda la razón de ser del respaldo.
- **`detraccion.estado`** — informativo, y su propia descripción decía que quien lee el documento no se fía de él.
  Medido: el motor no lo escribe nunca y las cadenas `PROVISIONADO` y `PAGADO` **no salen de él** —lo que la api
  publica son los dos cubos del diagnóstico—. Un enum publicado para un campo que nadie escribe es una trampa. Los
  dos huecos que sí son el estado, el número de constancia y su fecha, se quedan.
- **`detraccion.codigo_interno` ya no era válido**, y no se sabe desde cuándo: el bloque tiene
  `additionalProperties: false` y no lo lista. La enmienda 0017 lleva escrito «el campo sigue siendo válido». No se
  reescribe —una enmienda es el registro de una decisión—: se marca `reemplazada` y la corrección va en su cierre.

Las enmiendas **0017** y **0018** pasan a `reemplazada`; la **0011** y la **0022** llevan su nota de cierre, y la
0022 explica por qué esto se pudo hacer: una vez que el tributo vive en un bloque tipado, el bloque identifica la
línea y la etiqueta deja de aportar nada. **No se mueve ni se renumera ninguna**, que es lo que se había propuesto:
el número es su identificador, doce sitios la citan por su ruta y el repositorio es público.

### El pre-mayor sigue informando los papeles, y es el hallazgo de esta versión

El plan medía que la aplicación **no lee `linea.rol` en ninguna parte**, y es cierto. Lo que no vio es que el
pre-mayor lo **recolecta**: `resumen.por_cuenta` publica `roles` por cuenta, y de ahí sale una columna del informe
de la aplicación y de su herramienta MCP, con su propio test. Retirar el campo sin más la habría dejado vacía en
silencio, y el contador habría perdido ver que su 42 hace de `tercero` y de `recorte` en el mismo asiento.

**`por_cuenta` recibe el libro y deriva.** La api está por encima de `drivers` y puede; `contable/resumen` no, y es
justo lo que la capa garantiza, así que el núcleo sigue solo AGRUPANDO lo que recibe y nunca calcula un papel. El
informe derivado es **idéntico** al que salía del campo: comprobado sobre los tres meses caracterizados, dieciséis
cuentas, cero diferencias. Sin libro la columna viene vacía y **`roles_derivados` lo dice**, porque una columna
vacía que parece un dato es peor que no tenerla; un libro que no declara roles —tesorería— también, que es una
pregunta sin respuesta; y un tipo que el motor no conoce **sí** para.

### Retirado del paquete · el andamio, y solo el que lo era

De los seis candidatos del inventario, **tres lo eran y tres no**, y lo que decidió cada caso fue medirlo:

| Se va | Por qué |
|---|---|
| `drivers.ALIAS` y su rama de `obtener()` | Vacía desde la 4.0, que retiró el único alias que hubo. `ruff` no la cazaba porque el `if` «usa» la variable |
| `_obsoleto.resolver`, `reexportar` y `funcion_obsoleta` | La maquinaria de las rutas de módulo de la 0.x, sin usuarios desde que la 7.0 cobró los seis puentes de la 6.4.0 |
| `contrato.CANALES_RENOMBRADOS` | La 8.0 renombró dos canales «sin aviso previo y a propósito, porque los nueve drivers que existen son de este repositorio». Dos mayores después, nadie puede tener uno con el nombre viejo |

**Lo que mantenía vivos los dos primeros era un test que se inventaba un alias y otro que inventaba un módulo**: un
circuito cuyo único ejercicio es un test que lo fabrica no es un mecanismo en pie.

Y lo que se queda, que es la otra mitad del trabajo:

- **`RutaObsoleta`, `avisar` y `RETIRO`** no son andamio sino **protocolo publicado**: el `pyproject.toml` apunta
  ahí su `filterwarnings`, `INTEGRAR.md` le dice a quien integra que corra su batería con
  `-W error::contaperu._obsoleto.RutaObsoleta`, y la aplicación lo hace. `RETIRO` pasa a `"11.0"`.
- **`configuracion.CLAVES_RETIRADAS`**, porque **la configuración no la versiona el estándar**: una guardada hace
  dos años llega tal cual y su mensaje es la única guía que recibe quien la tenga.
- **`RETIRADOS_EN_0_3`**, que tampoco es un puente: `cuenta_contable` dentro de un comprobante es donde una persona
  la pone por intuición. Es el mismo mecanismo que `asiento.lineas.PISTA_DE_LA_CLAVE`, que nació en esta tanda para
  decirle a quien manda un `rol` por dónde migrar.
- **El argumento `imputacion=`**, que el inventario tenía por andamio de la 1.0 y no lo es: la aplicación usa el
  bloque `imputaciones` del documento, pero el argumento es la forma de imputar **sin tocar el documento**.

### Arreglado · once promesas de versión que habían quedado atrás, y su guardián

`INTEGRAR.md` titulaba «Lo que promete la 7.x» y prometía firmas estables «hasta la 8.0» con el paquete en 9.2.0;
el `README.md` y `contaperu/api/__init__.py` decían «hasta la 2.0», ocho mayores atrás; `CLAUDE.md` hablaba de «la
2.x»; y `ARQUITECTURA.md` daba un `RETIRO` que no era el que estaba escrito.

Es la misma clase de error que `_obsoleto.RETIRO` cometió **tres veces** hasta que la 6.2.0 le puso un test, así
que entra el test: once frases exactas que se ponen rojas de golpe el día que el paquete suba de mayor. Van como
frase y no como patrón a propósito — «hasta la 3.10» sale treinta y seis veces en el repositorio y casi todas son
historia.

Y uno más de la misma familia: **el índice de las enmiendas declara el estado de cada una y nada lo comprobaba**.
Tres estaban desfasados al cerrar esta versión. Ahora un test los ata.

### Cambiado · el CSV y el kit de columnas

El CSV pierde `doc_tipo` y `ref_tipo`, que salían **siempre vacías**, y el kit de columnas deja de admitir esas dos
rutas por lo mismo que dejó de admitir `codigo_interno` en la 4.0: una columna que declare un campo que ninguna
línea lleva sale vacía en silencio, que es lo que esa tabla existe para impedir.

Su columna `rol` **se queda, ahora derivada**: un CSV no es el estándar y puede llevar las columnas que quiera, y
existe por una decisión de la 1.0 —que quien lea ese archivo no tenga que adivinar—. Para eso el kit gana el
concepto de **ruta derivada** (`columnas.DERIVADAS`), que es donde tenía que estar, al lado de `kit/rol.py`.

El documento de `asiento_contable` deja de llevar el `rol` de cada línea, porque **es** un documento del estándar.

### Cómo migrar

**Si produces documentos con el motor, nada**: la clave de versión la estampa él y el `rol` ya no lo escribe.
`contaperu.api` no cambia una firma más que una: `por_cuenta` acepta un `libro` opcional.

**Pero si lees la columna `roles` del pre-mayor, hay una línea que cambiar**: `por_cuenta(lineas)` devuelve
`roles: []` y `roles_derivados: false`, porque el papel ya no viaja en la línea y sin el libro nadie puede
derivarlo. Pásale el bloque `libro` del documento —`por_cuenta(lineas, libro)`— y la columna vuelve idéntica a la
de antes. Es el único sitio donde esta versión quita algo que alguien estaba leyendo, y se dice primero por eso.

**Si escribes documentos a mano o guardas documentos de la 1.0**, está todo en
[`estandar/MIGRAR-A-2.0.md`](estandar/MIGRAR-A-2.0.md): cuatro claves que se quitan —`linea.rol`,
`documento.tipo`, `referencia.tipo` y `detraccion.estado`—, la clave de versión y las URL del tag nuevo. El motor
**no lee un documento que se declare `1.0`**, y su rechazo nombra las cuatro.

**Si llamas al paquete `asiento` directamente**, el campo `rol` ya no existe en `LineaDiario` y `de_dict` rechaza
una línea que lo traiga **diciendo por dónde migrar**. Si necesitas el papel: `drivers.kit.rol.rol_de(linea, libro)`.

**Si tienes un driver de terceros**, dos cosas: el canal ya no acepta los nombres de la 7.x —`tributario` e
`intercambio`—, y una columna no puede declarar las rutas `documento.tipo` ni `referencia.tipo`. Tu `Columna.rol`
sigue valiendo: es configuración de tu driver y no el rol de una línea, y ahora una invariante exige que el papel
que declares sea uno que la derivación sepa producir.

---

## [9.2.0] — 2026-10-10 · nunca se etiquetó

> **Esta versión no tiene tag ni Release**, así que no se puede instalar: su contenido sale publicado dentro de la
> **10.0.0**, que la absorbió al día siguiente. Se queda escrita porque es la mitad del trabajo que hizo posible el
> retiro del campo —derivar el papel y comprobar que la derivación es fiel—, y porque la 10.0 la cita. Quien venga
> de la 9.1.0 adopta la 10.0.0 y recibe las dos.

**El `rol` de una línea deja de leerse en ninguna parte.** Sigue emitiéndose, ninguna salida cambia y los dos
snapshots quedan intactos; lo que cambia es que ya **nadie decide por él**, porque los dos drivers que lo leían
ahora lo derivan de los datos que la línea trae. Es el paso que convierte el campo en pura salida, y el que hace
que retirarlo del estándar sea una línea y no un rediseño: **no se puede quitar un campo que algo lee.**

De dónde sale (John, 10-oct-2026): el núcleo se está volviendo **la base de un ERP**, y de ahí un principio — *lo
que existe para los sistemas de destino no puede vivir en el núcleo*. El rol lo inventamos nosotros. **Ningún
estándar abierto del asiento lo tiene**: XBRL GL usa `account` + `documentType` + `debitCreditCode`; SAF-T
distingue la línea por los datos que trae (`CustomerID`/`SupplierID`, `TaxInformation`); Beancount y hledger llevan
cuenta e importe con signo. El único precedente es Odoo, y **parte el vocabulario en dos**:
`product`/`tax`/`payment_term` en una factura y `liquidity`/`counterpart`/`writeoff` en un pago.

### Añadido · `drivers.kit.rol.rol_de(linea, libro)`

La derivación, en la capa que la usa. Es la lógica de SAF-T más un término que el Perú añade:

| Lo que trae la línea | Su papel |
|---|---|
| un bloque `impuesto`, `retencion` o `detraccion` | ese mismo rol |
| su `debe_haber` es el lado del tercero de este libro | `tercero` |
| si no, y trae `contraparte_doc` | `recorte` |
| si no | `principal` |

El «lado del tercero» es `sentido_contraparte` de los rasgos del libro, **cambiado cuando el `tipo_cp` está en
`TIPOS_INVIERTEN`**: en una nota de crédito los dos lados se invierten, y una nota de crédito de compra **puede
llevar detracción**, así que el caso no es teórico. Un libro que no declara roles —tesorería— da
`RolNoDerivable`, que dice que no hay nada que derivar y no finge una respuesta.

**El orden de los dos últimos tramos se midió, y la primera versión estaba mal.** Preguntaba por `contraparte_doc`
antes que por el lado y falló en una línea de las 324 que produce la batería: **el cliente de una boleta**, que no
lleva RUC porque es un consumidor final, salía `principal` en vez de `tercero`. El sentido no tiene ese agujero.

### Cambiado · los dos drivers que lo leían, cada uno por su camino

- **CONCAR no necesitaba la derivación.** Su único uso era encontrar la línea de la detracción, y esa es la que
  lleva el bloque `detraccion` —la misma función ya escribía cuatro columnas así—. **Y arregla la vuelta**: una
  línea leída de un Excel de CONCAR no trae rol, así que volvía al archivo con el área (columna V) **vacía**,
  perdiendo lo que la ida había escrito. El snapshot no lo veía porque solo mira la ida.
- **STARSOFT sí la usa**, en sus cinco sitios: si una fila es la del total (en compras y en ventas), cuál es la
  línea de la detracción, qué líneas no se escriben y en qué orden salen las filas de un comprobante. Sus dos
  tablas siguen escritas con nombres de rol —son de ese driver, que es a quien le sirven—; lo que cambió es de
  dónde sale el rol con el que se comparan.

### Añadido · tres guardianes, y uno de ellos se amplía

- **`tests/test_rol_derivado.py`**, el que sostiene todo lo demás: exige `rol_de(linea, libro) == linea.rol` en
  **cada** línea de los tres meses que la batería caracteriza, por los cuatro drivers que producen líneas, con los
  seis roles del motor ejercitados. Más los dos casos que ese barrido no trae y que son justo los que ejercitan la
  inversión: la nota de crédito de una **venta** y la de una **compra con detracción**, donde el tercero y el
  recorte caen al lado contrario del que caen siempre.
- **El guardián sintáctico del `rol` pasa del núcleo a TODO el paquete.** Hasta aquí los drivers quedaban fuera
  porque allí el rol sí mandaba; ya no hace falta. Quedan **dos excepciones declaradas con su motivo, y el test
  falla también si una deja de hacer falta**: la api, que avisa de un rol fuera del catálogo y compara contra el
  catálogo entero para informar, y el examen del contrato de drivers, que compara `Columna.rol`, que es otra cosa.
- **La invariante que ata los dos `rol`**, que son dos cosas distintas con el mismo nombre.
  `configuracion.Columna.rol` es configuración de un driver —qué línea llena cada columna de su archivo— y **se
  queda**; lo que entra es que todo papel que una columna declare sea uno que la derivación sepa producir. Si no,
  esa columna no se llenaría nunca y nada lo diría.

**Cuatro mutaciones de la regla ponen el test rojo**: quitar la inversión de sentidos, cambiar el lado del tercero,
reordenar los dos últimos tramos y quitar el bloque de la detracción. La de la inversión está además automatizada
—se vacía `TIPOS_INVIERTEN` y la nota de crédito tiene que salir mal—, así que no sobrevive sin que nadie la
ejecute a mano.

### Arreglado · tres afirmaciones falsas en los documentos

`ARQUITECTURA.md` describía la tabla de rasgos con `rol_principal` y `rol_contraparte`, que son del **intento
intermedio que no sobrevivió** y que la propia 9.1 cuenta como descartado; decía «dos tests lo sostienen» con el
paréntesis de la referencia **vacío**; y contaba los roles de tesorería como `tesoreria` y `contrapartida` cuando
la tabla los declara **vacíos**. El último también estaba en un comentario de `tests/test_vocabulario.py`, al lado
del test que comprueba justo lo contrario.

### Lo que NO cambia

Ninguna salida: los dos snapshots —el Excel de CONCAR celda a celda y el de CONTASIS— y los tres meses de
caracterización quedan **intactos**, que es la prueba de que la derivación acierta. El motor sigue emitiendo el
campo, el esquema del estándar no se toca y el CSV sigue llevando su columna `rol`. Quien integre esta versión no
tiene nada que adaptar.

---

## [9.1.0] — 2026-10-10

**El dinero entra por el mismo circuito que un comprobante.** Con el tercer tipo de libro —`tesoreria`— y los dos
bloques de la enmienda 0024 en el esquema, un documento de puro banco ya es válido sin mentir: hasta ahora habría
tenido que declararse compra o venta, y era eso lo que mantenía la enmienda `reservada`.

**No asienta nada, y es a propósito.** El asiento de tesorería es el hito D6 y espera tres datos que no tenemos: la
norma para asentar el ITF —que además no tiene código en el Catálogo 05, así que su línea no se puede nombrar—, las
cuentas del PCGE con su cita, y un archivo del sub-diario de bancos que CONCAR haya aceptado. Lo que entra es lo que
sí se puede terminar hoy: **registrar, validar, cuadrar y conciliar lo que se pueda conciliar sin inventar reglas.**

### El estándar · `movimientos[]` y `constancias[]`

La **enmienda 0024 pasa de `reservada` a `aceptada`** y el esquema gana tres `$defs` —`movimiento`, `constancia` y
`referencia_de_constancia`— más dos claves en `properties`, **ninguna en `required`**. Es aditivo y **no sube la
versión del estándar**: es el segundo de los tres niveles de `estandar/LEEME.md` §Versionado, que ya nombraba
`movimientos[]` del banco como su ejemplo canónico. Quien no los entienda los ignora.

**Diez casos de conformidad nuevos** (33 → 43), que es lo que un ERP de fuera puede correr sin instalar nada: un
libro de tesorería con sus movimientos y ningún comprobante, una constancia de pago masivo repartida entre dos
comprobantes, las cuatro clases de referencia, y los seis rechazos que tienen que ocurrir.

### El cuadre es la puerta, y es lo que hace verificable cualquier vía de entrada

`revisar_tesoreria` por la api (la herramienta 16 del MCP, `POST /v1/tesoreria`): valida la forma, deduplica una
relectura, **cuadra la cadena de saldos de cada cuenta** y reporta lo que no cierra. Da igual de dónde salieron las
filas —el export del banco, un Excel convertido, un modelo leyendo un PDF—: si la cadena no encadena, el parseo está
mal y se dice **en qué línea**.

Eso es lo que permite que una IA participe sin que nadie tenga que creerle, y no es una opinión: la investigación de
2026 encuentra que la confianza que reporta un modelo **no separa de forma fiable** lo correcto de lo incorrecto, y
que lo que sí funciona es una comprobación determinista al lado. La teníamos construida desde la 8.2 sin usar.

**El saldo inicial de cada cuenta se deduce si nadie lo declara, y se dice cuál fue cuál** (`saldo_inicial_declarado`).
Está en la cabecera del extracto, así que es de quien lee el archivo; sin él, se saca del primer movimiento y la
cadena se comprueba de la segunda línea en adelante. No es un consuelo: el caso real que destapó el ITF rompía justo
en la segunda fila del mes.

### Dos puertas que faltaban en el núcleo

- **No se puede repartir más de lo que se pagó.** Lo que ninguna referencia reclama se informa y **no se cierra**
  —un cargo lleva el ITF dentro, y qué es ese resto lo decide el contador por la imputación—, pero reclamar 5 000 de
  un pago de 4 000 no es un juicio contable: es una suma que no cuadra. Es el cuadre propio de una constancia, y el
  equivalente de la cadena de saldos para un papel que no trae saldos.
- **Una cuenta que nadie declaró se nombra y no se adivina** (`tesoreria.sin_cuenta_declarada`). El `id` es la llave
  con la que el dinero se enlaza con su 104; hasta aquí un `id` mal escrito daba un movimiento perfectamente válido
  que no se podía casar con ninguna cuenta, y eso no se ve hasta el cierre.

### Arreglado · el rechazo que el estándar prometía y no estaba ocurriendo

El catálogo dice que «el driver que no declara un tipo de libro en sus `FORMATOS` lo rechaza limpio, **diciendo qué
libros lleva**». No pasaba: los ocho drivers contestaban **«No hay comprobantes que procesar»**, que es engañoso,
porque la razón verdadera es que ese destino no lleva ese libro.

Y no era una falta de mensaje —`drivers.formato_de` ya lo tenía bien—: era un **orden de comprobaciones**, y se
llamaba después de preparar. Ahora el tipo de libro se comprueba primero, y el error es
`drivers.LibroQueElDestinoNoLleva`, que nombra los que sí lleva. **Sigue siendo un `ValueError`**, que es lo que era
antes, así que quien lo atrapara por ahí no se rompe; y ahora es además un `ErrorContaperu`, así que quien atrapa los
errores del motor lo caza.

Nadie lo había notado porque hasta hoy no existía ningún libro del catálogo fuera de los dos que todos los drivers
llevan. **El tercero lo destapó, que es exactamente para lo que servía añadirlo.**

### Cambiado · los rasgos del libro, reagrupados (John, 10-oct-2026)

El cuadro de `modelo.RASGOS` pasa de nueve filas a seis, en tres bloques: **qué ES el libro** (origen, roles,
sentido, cuenta de contraparte), **qué reglas le tocan** y **a dónde va** (el sub-diario, que no es lo que define a
un libro sino por dónde sale, y tenerlo primero hacía parecer que sí).

Lo que faltaba eran **los roles**, y el catálogo ya los tenía desde el 1-oct-2026 sin que nadie los conectara. Cada
libro declara ahora **qué roles caben en su asiento** —una declaración, no un mapa— y de ahí se **deriva**
`asiento.ROLES_DEL_MOTOR`, que era una lista mantenida a mano. Los de venta y compra están medidos ejecutando el
motor; los de tesorería **se declaran vacíos**, que es la única afirmación comprobable mientras el motor no emita ni
una línea suya.

Hubo un intento intermedio con `rol_principal` y `rol_contraparte` que no sobrevivió al primer caso real: un libro no
siempre tiene un hecho y una contraparte —en un pago que cancela una deuda el hecho es el dinero, y en una comisión
del banco es el gasto—, así que preguntar «cuál es el principal» fuerza una respuesta que a veces es mentira. Odoo lo
esquiva no preguntándolo: su pago tiene `liquidity`, `counterpart` y `writeoff`, sin jerarquía.

**Si construyes un `Rasgos` por posición, el orden de sus campos cambió.** Nadie lo hace —el motor los construye por
nombre y lo normal es leerlos—, ningún campo desapareció y `roles` es nuevo; se dice por si acaso.

### Añadido · el rol no manda en el núcleo, y ahora es una promesa

`tests/test_capas.py` gana dos guardianes de una regla de arquitectura que era cierta **por accidente**: el `rol`
existe para que un destino encuentre la línea que su columna pide sin conocer la cuenta, así que los drivers se
bifurcan por él (diecisiete usos en siete ficheros) y **el núcleo no**. Ya lo decía en tres sitios sin test detrás:
la huella lo excluye, el resumen solo lo recolecta para informarlo, y la api avisa de un rol desconocido con «se lee
igual, el rol solo dice qué es. No rompe».

Uno es de comportamiento —se reescriben todos los roles y la huella, el cuadre y los importes no se mueven— y el otro
prohíbe que el núcleo compare un rol contra un valor. **Importa porque lo que existe para los sistemas de destino no
puede ser de lo que dependa la contabilidad**, y el núcleo se está volviendo la base de un ERP.

El sintáctico nació con un agujero que encontró su propia mutación: miraba `.rol` y `["rol"]`, y el núcleo lee el
campo con un accesor genérico. Ahora mira el subárbol entero de la comparación.

### Y lo que se buscó antes de escribirlo, para no rehacerlo

Las palabras del efecto de una operación sobre el efectivo —`entrada`, `salida`, `transferencia`— son las de la
**NIC 7** en su versión en español, la que publica el MEF del Perú: «Flujos de efectivo son las entradas y salidas de
efectivo y equivalentes al efectivo». Y son **tres** porque su **§9** excluye de los flujos los traspasos entre
partidas de efectivo: `transferencia` existe para poder quedar excluido y no contarse dos veces, que es la misma
razón por la que Odoo tiene `transfer` y ERPNext `Internal Transfer`.

`ingreso` se descartó con dos razones, y la de dentro es la más fuerte: **ya es una de las cinco clases de cuenta**
del catálogo, además del Registro de Ventas e Ingresos.

Y el límite que no se puede saltar: **una línea de extracto nunca es una `transferencia`**, porque eso es una
afirmación sobre un *par* y el extracto no la hace. Se declara —una constancia con una referencia `cuenta_propia`— o
se propone, y quien propone nunca confirma.

---

## [9.0.1] — 2026-10-10

**Se retiran del repositorio los datos reales de una cuenta bancaria.** Es la regla 6 —«nunca datos reales en el
repositorio»—, la primera de las siete que no se negocian, y la 8.2 la rompió al escribir la forma de la tesorería
con un extracto real delante: se quedaron dentro el **CCI, el número de cuenta y el saldo** de una cuenta de verdad,
dos movimientos con sus importes y la razón social de la empresa. Un CCI con su número de cuenta es la coordenada
para mandarle dinero a alguien, y un saldo es la posición de caja de una empresa.

Estaban en **seis sitios**, y tres de ellos viajan dentro del paquete que se instala: `tests/test_tesoreria.py`,
`contaperu/tesoreria/cuentas.py`, `contaperu/tesoreria/movimientos.py`, `contaperu/tesoreria/cuadre.py`, la enmienda
0024 y este mismo CHANGELOG. **El hallazgo que cada sitio documentaba se queda** —que el ITF se descuenta del saldo
y no está en la columna del importe sigue siendo la trampa que hace cuadrar mal a un lector nuevo—; lo que se fue es
el número. La cadena que lo demuestra es ahora inventada y redonda: 1 000,00 + 500,00 − 200,00 − 0,20 de ITF =
1 299,80, con la misma propiedad y más legible.

**Lo que no se puede deshacer, dicho sin adornos:** el historial de git no se limpia, y la 9.0.0 ya salió a GitHub
y a PyPI con esos datos dentro. Esta versión hace que dejen de estar en la vigente, no que nunca hayan estado.

### Añadido · el guardián que faltaba

`tests/test_datos_reales.py`. La regla 6 era **la única de las siete sin un test**, y lo que pasó es exactamente lo
que pasa cuando una regla depende de que nos acordemos: lo encontró una persona buscando un ejemplo. Vigila las dos
coordenadas que identifican a alguien:

- **El CCI, con tolerancia cero**: cualquier cadena de 20 dígitos que no sea una de las declaradas seguras cae, y
  también la forma con espacios o guiones con la que cada banco lo imprime. Es el que habría cazado esto.
- **El RUC, con una regla más fina**, porque el motor valida la contraparte y la batería necesita RUC con el dígito
  verificador correcto. La convención que ya usaba el resto es que un RUC inventado se delata con una corrida de
  dígitos repetidos, así que uno con dígito válido tiene que ser de los cuatro declarados o llevar su corrida.

El test se barre **a sí mismo**, y eso se notó al escribirlo: sus propios literales de mutación lo pusieron rojo, así
que se componen en tiempo de ejecución. Y muerde, comprobado volviendo a meter el CCI en el paquete.

### Cambiado · dos RUC que podían ser de alguien

De los diecinueve RUC con dígito verificador válido que había, diecisiete llevaban su corrida y **dos no**. Se
reemplazaron **sin averiguar de quién eran**, porque la regla no admite el beneficio de la duda y consultarlos en
SUNAT habría sido preguntar por una empresa a un tercero sin necesidad.

Uno de los dos vivía en el documento congelado del estándar, así que **su huella cambió a propósito**: el diff son
tres apariciones del RUC y las dos copias de la huella, y nada más. No toca el Excel de CONCAR ni el de CONTASIS.

---

## [9.0.0] — 2026-10-10

**El eje del libro deja de ser un booleano y pasa a ser una tabla.** Es la única cosa que rompe, y rompe a
propósito: hasta la 8.x veinte funciones recibían `es_venta: bool` —catorce de ellas públicas—, el motor usaba
`not es_venta` para decir «es compra» en medio centenar de sitios, y **no decir nada significaba compra**.

Mientras el catálogo tuvo dos libros eso fue correcto. Con tres deja de serlo, y de la peor manera: un libro nuevo
—el diario de un ERP, que es el hito B13— habría salido tratado como una compra **sin un solo error**, con el debe
y el haber invertidos y la contraparte en la cuenta equivocada. La 8.2 puso una puerta que lo paraba; esto lo
arregla, que es distinto.

**Ninguna salida cambia.** Los dos snapshots —el Excel de CONCAR con sus 52 casos y el registro de CONTASIS— no se
movieron ni una celda, y es la prueba de que esto es un refactor y no un cambio de contabilidad.

### Cambiado · lo que rompe

- **`es_venta: bool` → los rasgos del libro** en veinte funciones: diecisiete de `contaperu.asiento` —catorce de
  ellas en su superficie congelada— y tres de `contaperu.tributos.igv`, que no es un módulo congelado. Las tres
  tablas de abajo las nombran una por una.
  Con un `Libro` delante se pasa `libro.rasgos`; sin él, `modelo.RASGOS["venta"]` o
  `["compra"]`. Acepta las tres formas: unos rasgos, un `Libro` o el tipo por su nombre. Cómo migrar, con su
  tabla de antes y después, en `INTEGRAR.md` §Versiones.
- **Un booleano no se interpreta: para.** Un `True` que se colara elegiría la rama equivocada en silencio, que es
  justo lo que esta mayor viene a quitar, así que el error dice qué escribir en su lugar.
- **Omitir el libro tampoco vale.** Era el defecto de la firma y era el error: una función que supone «compra»
  cuando nadie se lo ha dicho. En los tests ese defecto **no desapareció, bajó al test**, que es su sitio: ahí sí
  hay un libro implícito, el del fichero.

### Cómo migrar

**Si usas `contaperu.api`, nada**: sus firmas no cambian y su superficie congelada lo demuestra al pasar sin
regenerarse. Esto lo nota quien llama al paquete `asiento` o a `tributos.igv` por su cuenta.

La comprobación es un `grep` de `es_venta` en tu código, y la regla es una sola: **donde pasabas el booleano, pasa
los rasgos del libro.**

| Hasta la 8.x | Desde la 9.0 |
|---|---|
| `asiento.faltantes_para(cs, config, True, exige)` | `asiento.faltantes_para(cs, config, libro.rasgos, exige)` |
| `asiento.sub_diario(c, config, libro.es_venta)` | `asiento.sub_diario(c, config, libro.rasgos)` |
| `asiento.cuenta_tercero(c, config, False)` | `asiento.cuenta_tercero(c, config, RASGOS["compra"])` |
| `asiento.faltantes_para(cs, config)` *(sin decirlo)* | **ya no vale**: hay que decir el libro |

Con un `Libro` delante es siempre `libro.rasgos`; sin él, `modelo.RASGOS["venta"]` o `["compra"]`. Y vale cualquiera
de las tres formas: unos rasgos, un `Libro` o el tipo por su nombre.

**Lo que NO cambia**, para que nadie lo toque de más: `Libro.es_venta` sigue existiendo y `Libro.es_compra` también,
así que todo lo que pregunta al libro directamente se queda como está. Lo que cambia es lo que **recibía el eje por
parámetro**.

**Son veinte funciones, y catorce de ellas son las públicas.** La distinción importa justo al hacer el `grep`,
porque la superficie congelada no es la lista completa:

| Dónde | Cuántas | Cuáles |
|---|---|---|
| `contaperu.asiento`, en la superficie congelada | 14 | `lineas_del_comprobante`, `faltantes_para`, `exigir_requisitos`, `numerar`, `numerar_en_orden`, `sub_diario`, `sub_diarios_presentes`, `correlativos_de_partida`, `partes_de`, `cuenta_tercero`, `reparto_no_cuadra`, `repartos_que_no_cuadran`, `comprobantes_sin_cuenta`, `comprobantes_sin_centro` |
| `contaperu.asiento`, fuera de ella | 3 | `cuentas_del_asiento`, `cuentas_sin_denominacion`, `comprobantes_sin_clase` |
| `contaperu.tributos.igv` | 3 | `igv_del_asiento`, `base_imputable`, `clase_de_igv` |

`contaperu.tributos` no es un módulo congelado, así que esas tres nunca estuvieron cubiertas por el test de
superficie. El mapa completo, en `INTEGRAR.md` §Versiones.

### Sin aviso previo, y es una excepción

`CLAUDE.md` promete que lo que se retira avisa durante toda la mayor anterior, y **`es_venta` no avisó en ninguna
8.x: se sustituyó de golpe.** Fue a propósito —un puente que siguiera aceptando el booleano mantendría vivo justo el
camino que esta mayor viene a cerrar— y se pudo hacer porque el único consumidor fija su versión y es de la casa,
con la `rc` haciendo de periodo de prueba. Queda escrito como excepción y no como costumbre, aquí y dentro de
`_obsoleto.py`.

Y conviene decir por qué un aviso no habría servido en este caso concreto: lo que había que avisar es un **parámetro
posicional**. Un `True` en la tercera posición no se puede deprecar sin aceptarlo, y aceptarlo es elegir la rama
«venta» o «compra» en silencio, que es el fallo. El aviso llega igual, pero como error y en el momento de la
llamada: `LibroSinRasgos` dice qué escribir en su lugar.

### Añadido

- **`modelo.Rasgos` y `modelo.RASGOS`**: por cada tipo de libro, qué sub-diario usa, con qué cuenta se salda, a
  qué lado va el hecho, si su IGV es crédito fiscal, si lleva detracción y honorarios, y de qué bloque salen sus
  líneas. Cada campo era un `if es_venta` repartido por el núcleo. La contraparte no se declara: se deriva, porque
  es la partida doble.
- **`modelo.rasgos_de`** y **`Libro.rasgos`**, y **`modelo.LibroSinRasgos`** para el que se equivoque.

### Lo que esto compra, dicho sin adornos

Añadir un libro pasa de auditar cincuenta `if` a rellenar una fila, y **lo que el motor todavía no sabe hacer se
nota**, porque hay que rellenar el campo y no hay con qué. Eso último es la mitad del valor: la tabla es también un
inventario de lo que falta.

Lo que **no** compra, y conviene no confundirlo: esto no acerca el asiento de un movimiento bancario. Las veinte
funciones parten de un `Comprobante` y preguntan cosas que un extracto no tiene —sigla, IGV, detracción, cliente o
proveedor—, así que un pago necesitará su propio camino de generación, no un tercer valor en el mismo. Lo dice el
catálogo de roles desde la 1.1: «de un comprobante no sale una depreciación ni un pago».

### Una advertencia sobre el mecanismo, que la encontramos haciendo esto

**El test de superficie pública no caza este cambio.** De `contaperu.api` congela las firmas, pero de los módulos
de extensión —`asiento`, `modelo`, `lectores`, los drivers— congela **solo los nombres**, y los catorce nombres
siguen ahí (de `tributos` no congela nada). Así que la promesa de la mayor cubre este cambio por su número de versión y por el CHANGELOG, no por
la batería. Quien integre: el `grep` de `es_venta` es la comprobación, no el test.

---

**El eje cambió: de una capa encima de tu sistema contable a la base para cualquier ERP** (John, 10-oct-2026).
Durante un año el proyecto se ordenó por los sistemas que ya existen —primero la compatibilidad con CONCAR y
CONTASIS, después un lenguaje común, y encima las preguntas de un agente— y el frente del ERP se despachaba en una
frase: «ya quedó abierta en la 1.0». Ahora manda lo contrario: **el lenguaje común es el centro y el motor es la
base sobre la que se construye un ERP nuevo**, porque la aplicación que lo integra está creciendo hacia uno
—bancos, conciliaciones, más SUNAT— y el motor le tiene que poner esa base, versión a versión.

**La capa encima no se retira, y eso es parte de la decisión**: nadie tiene que dejar su sistema contable, el
cambio no puede ser abrupto y los drivers legacy siguen sin plazo. Lo que cambia no es qué hace el motor, es **en
qué orden crece**.

**Y aquí está el negativo, que es lo que importa si integras el motor: no hay nada que adoptar.** Ni una firma
cambia, ni un byte de ninguna salida, ni un valor de ningún catálogo. Es un cambio de prioridad escrito en los
documentos; el código que lo ejecute vendrá en versiones futuras, cada una con su propia entrada aquí.

Al reordenar aparecieron **tres hitos cumplidos que la hoja nunca marcó**, y son los que hacen cierta la frase «ya
tiene la base de un ERP»: no era una aspiración, era que la tabla estaba atrasada. **B8 y B9 salieron en la
3.4.0** —`resumen`, `por_cuenta`, `campos_del_comprobante` y `REGLAS`, los cuatro en la api y en su superficie
congelada— y **A4 en la 6.0.0**, con su ✅ dentro de su propia fila desde el 7 de octubre. Con eso el frente del
ERP queda con tres hitos vivos.

### Retirado

- **Los tres documentos de trabajo de la raíz** (John, 10-oct-2026): `API-DE-REGISTRO.md` (1 982 líneas),
  `STARSOFT-INTEGRACION.md` (820) y `LIBROS-Y-CUENTAS.md` (630). **3 432 líneas, y la raíz pasa de trece ficheros
  `.md` a diez.** Los tres habían contestado su pregunta: el primero salió entero en `open-accounting` 1.0, el
  segundo levantó un formato que la máquina ya confirmó con dos meses importados, y el tercero vio entrar su
  candidata E en la 5.0. Lo que quedaba vivo **se mudó en vez de perderse**:
  - **la investigación va a `REFERENCIAS.md`**, que pasa de 264 a 584 líneas y de mirar un escalón a mirar tres —el
    asiento, el registro del comprobante y la clasificación de la cuenta—, cada uno con su fecha en la cabecera.
    Entra lo que no estaba en ningún otro sitio: la tabla de nueve sistemas que compara `Bill` e `Invoice` (y no
    `JournalEntry`), el modelo semántico de EN 16931 con sus `BT-`/`BG-` —donde está la razón de que el estándar
    sacara la cuenta del comprobante: en Europa tampoco es parte de la factura—, los doce patrones del estándar de
    facto, las dos tablas de «cómo lo resuelve el mundo» que sostienen las enmiendas 0009, 0010 y 0011, PCAOB AS
    1105, y la determinación de cuentas de OFBiz, iDempiere y Business Central;
  - **las ocho propuestas vivas van al §8 de `HOJA-DE-RUTA.md`**, del 37 al 44. Cuatro son las candidatas A, B, C y
    D, que dejaban escrito que entrarían ahí «con su número, cuando el refinado cierre»; dos son agujeros
    verificados que no estaban apuntados —un importe numérico con tres decimales todavía valida, y el centro de
    costo solo llega a la línea principal—; y dos salen del plan de cuentas real de la empresa que lleva STARSOFT;
  - **los descartes van con su motivo escrito, no citado**, que es lo que se aprendió al retirar
    `INTEROPERABILIDAD.md`: los cinco motivos por los que el modelo de Odoo no puede *ser* el estándar, los ~250
    subtipos de QuickBooks que son «el camino del que no se vuelve», la representación JSON de UBL, el rol por cada
    hecho nuevo y la tabla cuenta → rol. Y en el §6 de la hoja de ruta, el tercer libro de honorarios con sus
    cuatro costos desglosados;
  - **la fuente del formato de STARSOFT baja al código**, que es la parte que no era obvia: ese documento era **la
    única copia pública de la tabla de campos del manual**, porque `CONT_COMPRAS` y `CONT_VENTAS` son del
    fabricante y `.gitignore` los bloquea prometiendo en su lugar que «lo que entra aquí son LOS DATOS». Entra
    `datos.CAMPOS_DEL_MANUAL` con los 39 ítems de compras y los 34 de ventas, su longitud, su obligatoriedad y su
    condición.
- **El hito A5** (`starsoft_web`, el cuerpo JSON de la API de STARSOFT Web). Era el único hito cuya investigación
  declarada era uno de los documentos retirados, y el §7 de la hoja de ruta no admite un hito sin el dato que lo
  destraba. **El canal `api_erp` sigue reservado**: su criterio nunca fue el hito, sino que exista un formato que
  `erp` no pueda llevar.

### Cambiado

- **La hoja de ruta se reordenó entera** por el eje nuevo: el §2 —el párrafo de orden, el grafo de dependencias y
  la tabla— se rehízo junto, porque sus tres piezas se contradecían entre ellas y el grafo no tenía nodos para una
  docena de hitos que solo vivían en la tabla. El orden pasa a ser: lo que a un ERP le falta, el banco, SUNAT, y
  los legacy en paralelo.
- **Seis hitos nuevos**, cada uno con el dato o el caso real que lo destraba. **B13** es el hueco grande y el más
  barato de describir: `tipos_de_libro` tiene dos valores, `venta` y `compra`, así que **un ERP no tiene con qué
  nombrar un asiento de planilla, de depreciación o de destino** —595 de los 1 441 de un mes real—. **B14** y
  **B15** son el escalón de abajo, la determinación de cuentas con dimensiones y el nivel fino de la cuenta.
  **C17** dice cómo se integra más API de SUNAT sin romper nada: **describiendo**, con el molde que la 8.1 demostró
  con el SIRE, porque el núcleo puede saber la URL y no puede llamarla. **D8** es el registro de bancos **como
  contrato y no como estado** —`cuentas_bancarias*` lo aporta quien llama, con el molde de
  `imputaciones` y `correlativos`, que ya lo hacen—, y es el único de su frente que no espera un archivo. **E8** cierra el `118.005` numérico
  que todavía valida.
- **Una regla de trabajo nueva, en el §7 de la hoja de ruta**: **el motor va primero y el producto adopta
  después.** Nada se construye primero en la aplicación, y de ahí una consecuencia que conviene tener fechada
  porque es la que se va a tentar: **un hito no se da por cumplido porque una aplicación ya lo tenga**.
- **El posicionamiento, en los cuatro sitios que decían media verdad**: `estandar/LEEME.md`, que es lo que leería
  quien construye un ERP y se presentaba solo como «el idioma intermedio» entre sistemas que ya existen;
  `INTEGRAR.md`, que se titula «Integrar ContaPerú en un ERP» y no posicionaba nada; el párrafo de cierre de
  `ARQUITECTURA.md`, que fijaba el orden que el eje invierte y ahora lleva las dos versiones, porque la primera
  explica cómo se construyó esto; y la única mitad sola del README.
- **La portada lo dice desde la primera frase**, y los tres canales van en el orden nuevo —ERP, SUNAT, legacy— en
  los cinco sitios donde el README los enumera y **en el diagrama**, que se redibujó. El glosario no: es un
  diccionario, y ahí SUNAT, SIRE y PLE van seguidos porque los dos últimos son definiciones del primero.
- El mensaje con que el contrato rechaza un driver de canal `api_erp` **ya no cita el hito A5**, que no existe:
  dice el criterio y nada más. Lo ve quien escribe un driver de terceros, así que se cuenta aquí.
- El driver de STARSOFT pasa de **«EN PRUEBAS» a aceptado** en su propio docstring, que era el último sitio del
  repositorio que se contradecía con el README y la hoja de ruta: STARSOFT importó un mes de compras el 7-oct-2026
  y uno de ventas el 8.

### Arreglado

- Lo que la documentación decía mal y nadie veía: los recuentos de `drivers/starsoft/proyeccion.py` (38 y 34
  columnas cuando son 35 y 27 desde que cambió la fuente), la columna del documento anulado citada como `Y` y `S`
  cuando son `AC` y `T`, la tabla del asiento de `REFERENCIAS.md` con un `rol: igv` obsoleto desde el 1-oct-2026 y
  dos citas suyas a `drivers/contrato.py`, que es un paquete desde la 6.4 y se escapaban del guardián de
  `test_documentacion.py` solo por no llevar el prefijo `contaperu/`.
- `CUENTAS_POR_DEFECTO` de STARSOFT dice ahora que la instalación real escribe `70410100` donde el manual escribe
  `70410001`: la discrepancia estaba documentada y el código la callaba.
- **Dos cosas en producción que la portada no anunciaba**, y el principio del proyecto corta en los dos sentidos:
  solo se anuncia lo que está en producción, y lo que está, se anuncia. La tabla de estado tenía un grupo «SIRE» de
  una sola fila cuando el canal se llama `sunat` desde la 8.0 y lleva **tres** drivers —`ple` y `ple_plan` escriben
  el Libro Diario y el detalle del plan contable desde la 4.2 y la 4.3, contra un libro presentado y aceptado—. Y
  no se nombraba en ningún sitio **lo que un ERP recibe y no tiene por qué escribir**: `resumen` y `por_cuenta`,
  `campos_del_comprobante` y `REGLAS`, y la batería de conformidad que se corre sin el motor y en cualquier
  lenguaje. El diagrama también lo decía a medias: su caja de SUNAT nombraba solo el SIRE.
- **«No se conecta a SUNAT» se había quedado a medias con la 8.1.** Sigue sin salir un paquete a la red, pero el
  motor **sí sabe cómo es la API del SIRE** y arma la petición exacta, para que quien la envíe no tenga que
  adivinarla. Saber es un dato; llamar es entrada y salida. Dicho así es un rasgo y no una carencia.

---

## [8.2.0] — 2026-10-10

> **Esta versión no se publicó** (decisión de John, 10-oct-2026): no tiene tag, no tiene Release y no está en
> PyPI, así que `contaperu==8.2.0` no existe. Todo lo que trae **salió dentro de la 9.0.0**, el mismo día y unas
> horas después; quien quiera la tesorería instala la 9.0.0. La sección se queda porque esto es la bitácora y
> cuenta lo que entró y cuándo, no solo lo que se distribuyó. Publicarla ahora sería sostener una versión que
> nadie pidió y que solo se diferencia de la 9.0.0 en no traer la rotura del eje.

**La base de la tesorería, sacada de nueve estados de cuenta de producción.** El paquete que `ARQUITECTURA.md`
llevaba reservado como `banco/` entra como **`contaperu/tesoreria/`**: una constancia de pago de tributos o el
reintegro de una caja chica no son del banco, y es la palabra que el propio estándar ya usa para esto.

Nada de esto cambia una salida: ni el Excel de CONCAR, ni el TXT del SIRE, ni una firma de las que había. Lo que
entra es forma nueva, y un arreglo que no se nota hoy y evita un error caro mañana.

### Añadido

- **`contaperu/tesoreria/`**, paquete hoja del núcleo —como `sunat/`, nadie de dentro lo importa y su público es
  quien integra— con cuatro piezas. `CuentaBancaria`, que es lo que declara quien llama **con su cuenta contable**:
  la 104 del PCGE es un dato de la empresa —la de soles no es la de dólares— y el motor no la deriva ni cuando
  conoce el banco. `Movimiento`, una línea de extracto con la identidad que impide duplicar al releer un mes con
  solape. `Constancia`, la prueba de **una** operación, con `referencias` de cuatro clases —un comprobante, un
  tributo del Catálogo 05, un traspaso propio o texto libre— que es lo que la hace valer para cualquier pago sin
  que el estándar enumere propósitos. Y el **cuadre de la cadena de saldos**, que es lo que convierte «leí un PDF»
  en «lo leí bien».
- **`api.validar_cuentas_bancarias`** (`POST /v1/cuentas_bancarias`, herramienta MCP), que es el hito **D8**. Para
  lo que impide reconocer una cuenta —un CCI sin sus 20 dígitos, una moneda que no es PEN ni USD, dos cuentas con
  el mismo `id`— y **avisa** de la que no declara su cuenta contable, que es lo que hay que pedirle al contador y
  no inventar. Las herramientas del MCP pasan de catorce a quince.
- **`asiento.TIPOS_DEL_MOTOR`** y **`Libro.es_compra`**, que son el arreglo que no se nota: ver abajo.
- La **enmienda 0024**, `reservada`: la forma de `movimientos[]` y `constancias[]` escrita sin tocar el esquema.
  `estandar/LEEME.md` ya nombraba `movimientos[]` como el ejemplo de bloque opcional que no sube la versión.

### Arreglado

- **El eje del libro dejaba decidir a un booleano sin nombre.** El motor usa `not libro.es_venta` para decir «es
  compra» en el sentido debe/haber, en el crédito frente al débito fiscal y en cliente frente a proveedor. Es
  correcto mientras el catálogo tenga dos valores; el día que tenga tres —el hito B13— **un libro nuevo saldría
  tratado como una compra, en silencio**, con el debe y el haber al revés. Ahora hay una puerta en el único sitio
  del motor que calcula ese booleano desde un `Libro`, y se niega con `LibroQueElMotorNoOrigina` nombrando los que
  sí sabe armar. Es el mismo recurso que `ROLES_DEL_MOTOR` usa en el otro eje desde la 1.1 del catálogo.
- La guarda común de los drivers decía «Tipo de libro no soportado» a secas mientras `ple_plan` escribía por su
  cuenta el mensaje que **nombra los libros que sí lleva**. Ahora lo dice el común, y lo heredan CONCAR, PLE y
  STARSOFT.
- El mensaje de `Libro` escribía «(venta|compra)» a mano, así que un valor nuevo del catálogo lo dejaba mintiendo.

### Lo que los archivos reales enseñaron, y que ningún diseño en papel habría encontrado

- **El ITF se descuenta del saldo y no está en la columna del importe.** Lo enseñó el extracto de BBVA de agosto
  de 2026; sus cifras **se retiraron de este repositorio en la 9.0.1** y la cadena que lo demuestra es ahora la
  inventada de `tests/test_tesoreria.py`: 1 500,00 − 200,00 da 1 300,00 y la línea trae 1 299,80, y esos veinte
  céntimos son el ITF. Sin eso, el primer lector habría cuadrado mal en la segunda fila del mes.
- **Cuatro de los nueve archivos no se abren con una librería estándar**: dos vienen cifrados con contraseña y dos
  traen la cabecera del PDF rota. Lo difícil de leer un extracto peruano no son las columnas.
- Cada banco escribe el signo a su manera —BBVA una columna con el importe negativo, Scotiabank y BanBif dos
  columnas—, así que el importe va siempre positivo y el sentido aparte, como ya hace `linea.debe_haber`.

### Lo que NO entra, y por qué

Ningún lector de ningún banco: cada parser entra con su archivo delante y su fixture anonimizado. Ninguna
conciliación, que es D3 y necesita dos archivos. Ningún asiento de tesorería, que es D6 y espera la norma del ITF
y un archivo que CONCAR haya aceptado —y el ITF **no tiene código en el Catálogo 05**, así que `linea.impuesto`
todavía no puede nombrarlo—. El motor sigue sin emitir una sola línea de rol `tesoreria`, y un test lo fija.

Tampoco entra el catálogo de códigos de banco, aunque estaba planificado: no se consiguió su fuente publicada, y
escribirlo de memoria sería una regla sin fuente. Lo que sí entra es la estructura del CCI —20 dígitos, 3+3+12+2—
verificada contra dos extractos que la imprimen con su separación a la vista.

---

## [8.1.1] — 2026-10-09

**`exportar` no era lineal, y ahora lo es.** El mes real de 3 018 comprobantes pasa de unos 5 s a **0,63 s**, y
5 000 filas de **12,77 s a 1,01 s**. Ninguna salida se mueve: el TXT del SIRE del mes real sale con el mismo
sha256 `570038c7a40cb4ff` y el snapshot de CONCAR no se movió ni una celda.

### Arreglado

- `pipeline/salida.py` excluía los tipos que un driver no lleva con `c not in fuera`, recorriendo una **lista** y
  comparando dataclasses enteras: O(n·m) con una comparación cara dentro. Eran **612 055 llamadas a `__eq__` para
  2 000 comprobantes**. Ahora excluye por identidad, que es exacta porque `fuera_de` **filtra** la misma lista y son
  los mismos objetos — el mismo recurso que `numerar_en_orden` ya usaba.

### Cómo se encontró, que es la parte que importa

No lo encontró nadie leyendo código: lo encontró **`herramientas/medir.py` en su primera ejecución**, que entró en
esta misma versión. `revisar` iba en línea recta —0,12 ms por fila a cualquier tamaño— y `exportar` pasaba de 0,3 ms
a 2,55. Una curva que se dobla es una regresión cuadrática, y se ve a simple vista en cuanto alguien la dibuja.

Es el argumento de por qué el arnés viaja en el repositorio: **una medida sin su arnés es una afirmación que nadie
puede contrastar**, igual que una regla sin su fuente.

### Añadido, fuera del paquete

Tres herramientas en `herramientas/`, que no viajan en la rueda:

- **`comprobar_sire.py`** contrasta el mapa de las once operaciones contra la API real. Recibe un **token** —nunca
  una Clave SOL: pedirlo necesita un almacén de credenciales, que es de quien integra— y se niega a llamar nada que
  no sea de grada `lectura`, porque el SIRE no tiene ambiente de pruebas. Existe por lo mismo que
  `extraer_pcge2026.py`: para que **cualquiera** pueda rehacerlo y auditarlo, en vez de confiar en un mapa que
  apareció de la nada.
- **`regenerar.py`**, una puerta para las ocho de `regenerar()` que la batería tiene repartidas, cada una con su
  conjuro de treinta caracteres.
- **`medir.py`**, el arnés de arriba.

## [8.1.0] — 2026-10-09

**`contaperu/sunat/`: la API del SIRE como funciones puras.** El motor sabía la URL desde el 21-sep-2026 —el catálogo
`datos/sunat/sire_api.json` describe las once operaciones con su ruta, su método, sus obligatorios, los tickets, el
TUS, los límites y la tabla de errores— pero no tenía ni una función que lo usara. Lo que faltaba no eran los datos:
eran las funciones, probadas.

### Añadido

- **`peticion(operacion, …)`** — el método, la URL y los parámetros de cualquiera de las once, validando lo
  obligatorio. Se le habla en el vocabulario del estándar (`registro="compra"`) y traduce al de la API
  (`codLibro="080000"`). Rellena solo lo que el catálogo respalda: el `codLibro` y el `codOrigenEnvio`, que vale 2
  desde la v22 del manual —el 1 de los manuales anteriores da 422—. Lo que va en la ruta no se repite en la consulta.
- **`estado_de_ticket(codigo)`** — qué significa un `codEstadoProceso` y si hay que seguir sondeando. La decisión que
  importa es la de los códigos que SUNAT **no documenta** y su API devuelve igual (07, 08 y 10, vistos en
  producción): no son ni éxito ni fracaso, así que se sigue preguntando. Darlos por terminados perdería el trabajo.
- **`clasificar_error(cod, errores)`** — el 422 con su trampa, que es la razón de que exista: **el código que importa
  vive DENTRO de `errors`** y el de arriba es casi siempre «422» a secas. Mirar solo el de arriba hace que el 1024 no
  se reconozca nunca, y el 1024 es la única idempotencia que la API ofrece. Dice además si lo que llegó es
  idempotente —«esto ya se hizo»: 1024, 1008, 1009— o reintentable, que solo lo es el 1351.
- `sire_api()`, `operaciones()`, `libros()`, `cod_libro_de(registro)` y `grada(operacion)` publican el catálogo y lo
  que hace falta para usarlo. La **grada** no es una anotación: dice si quien envía puede llamar una operación sola,
  y hace falta porque el SIRE **no tiene ambiente de pruebas** — toda prueba es contra producción con un RUC real.

### El núcleo puede saber la URL; lo que no puede es llamarla

Saber es un dato, llamar es entrada y salida. Lo que sale de `peticion` es un diccionario: quien tenga el socket lo
convierte en llamada con su cliente, su token y sus reintentos. `tests/test_frontera.py` sigue prohibiendo `httpx` y
`socket` en el núcleo, y eso es lo que hace que esto sea legítimo y no una grieta. **La credencial no cruza**: ni se
guarda, ni se pide, ni se nombra.

El sitio tiene precedente escrito: `ARQUITECTURA.md` ya decía «el banco — paquete reservado `contaperu/banco/` en la
capa núcleo; los conectores, fuera del paquete». Misma decisión, tomada antes.

### Lo que NO entra, y es la decisión que ordena el resto

**Los lectores de la forma de cada respuesta.** Eso no lo sostiene un catálogo: lo sostendría una respuesta real, y
no hay ninguna guardada. Traerlos tal cual no rompería nada — **congelaría un mapeo no comprobado en un repositorio
abierto**, con la solidez aparente que da estar en un motor con tests. Primero la evidencia.

Tampoco entra por la api ni por el MCP. Publicar una herramienta que arma peticiones a un tercero es una decisión
sobre el perfil del servidor abierto, y esa decisión está pendiente con su propio nombre en la hoja de ruta. Hoy se
usa como librería, que es donde vive quien envía.

### Dos cosas que aparecieron escribiéndolo

- **Un `0` es un valor.** `codTipoArchivo` vale 0 para el TXT (`libros.cod_tipo_archivo`), y la comprobación de
  obligatorios lo trataba como ausente: pedía un dato que ya estaba. Tiene su test, porque un `if not valor` vuelve
  solo.
- **El guardián de la frontera cazó el docstring de este paquete**, que nombraba el repositorio de una aplicación
  para explicar el reparto. Tiene razón: el motor es abierto y no supone ningún consumidor.

`sunat/` entra en el mapa de capas como **núcleo** y en `PERUANOS`, así que el día que algo no peruano lo importe
saldrá en el acoplamiento congelado. Y en la superficie pública, con sus trece nombres.

## [8.0.0] — 2026-10-09

**Una palabra por destino.** El canal del contrato de drivers deja de decir `tributario` e `intercambio` y dice
**`sunat`** y **`erp`**, con lo que `GRUPOS` —la tabla que los traducía a «SIRE», «Legacy» y «ERP» ante quien
integra— y su accesor `grupo()` desaparecen. Quien no escriba drivers no nota nada; quien tenga uno propio cambia
una línea.

### Quitado

- **`contrato.GRUPOS` y `contrato.grupo()`**, y con ellos la clave `grupo` de `drivers_disponibles` y de
  `verificar_driver`, de su esquema publicado (`api/esquemas/drivers.schema.json`, donde estaba en `required`) y de
  la salida del CLI. De la superficie congelada salen esos dos nombres y entra `CANALES_RENOMBRADOS`: de 57 a 56 en
  `contaperu.drivers.contrato`, **editado a mano con el motivo al lado**, porque `regenerar()` existe solo para
  añadir. El diff del fixture son tres líneas.
- Del `enum` de `forma` del mismo esquema sale **`construir`**, la forma que la 4.0 retiró y que el contrato
  publicado seguía ofreciendo.

### Cambiado

- **`tributario` → `sunat`** en `sire`, `ple` y `ple_plan`; **`intercambio` → `erp`** en `csv` y
  `asiento_contable`. `legacy` no cambia.
- Los mensajes del contrato hablan el vocabulario nuevo: «un driver de SUNAT escribe un registro o un libro de
  texto», «un driver de ERP proyecta la línea del comprobante».

### Por qué `sunat` y no `sire`

Porque **el canal no era el SIRE: eran tres drivers**, y a los tres se les ponía el grupo `sire`. El PLE es el otro
régimen de SUNAT, con otras normas y otro formato —la RS 234-2006 y la RS 286-2009 frente a la RS 112-2021 y la RS
040-2022—, así que el motor **llamaba SIRE al Libro Diario del PLE**. Y no de pasada: estaba congelado en un test,
que es lo que convierte un descuido en contrato. Ese test afirmaba `"ple": "sire"` y ahora afirma `"ple": "sunat"`.

Las dos palabras viejas describían además el **otro** eje: `tributario` el formato que se escribe e `intercambio` el
vocabulario con que se reciben las líneas, que es `VOCABULARIO` y ya tiene su campo. El canal contesta a quién se
entrega, y ahora lo contesta una sola vez.

### Cómo migrar

Si usas `contaperu.api` para exportar, nada. Si **escribes un driver**, cambia su `CANAL`:

| Hasta la 7.x | Desde la 8.0 |
|---|---|
| `tributario` | `sunat` |
| `intercambio` | `erp` |
| `legacy` | `legacy` (sin cambio) |

El contrato te lo dice al examinar el driver: «CANAL 'tributario' se renombró en la 8.0: usa 'sunat'». Y si leías
`grupo` de `drivers_disponibles` o de `verificar_driver`, usa `canal`: son los mismos tres destinos con el nombre
del canal, y `sire` pasa a `sunat` porque cubre también el PLE.

### Sin aviso previo, y es una decisión

`CANAL` lo declara un driver, y los nueve que existen son de este repositorio: los ocho de serie y el `diario_json`
de la batería. **No había a quién avisar** — y un aviso durante la 7.x habría puesto roja la propia batería, porque
el `filterwarnings` de `pyproject.toml` convierte `RutaObsoleta` en error y cinco de nuestros drivers declaraban el
nombre viejo. Lo que hay en su lugar es un rechazo que dice el nombre nuevo, con el trato de
`configuracion.CLAVES_RETIRADAS`. `RETIRO` pasa a `"9.0"`.

### Lo que se encontró de camino, y se arregló

- **Ningún test vigilaba el vocabulario de los documentos.** `test_documentacion.py` comprobaba nombres de driver,
  versión del estándar, rutas citadas y los recuentos del README; un `tributario` olvidado en un documento vigente
  no habría puesto nada rojo. Es el mismo despiste que dio origen a ese fichero. Ahora hay una regla sobre los nueve
  VIGENTES, y cazó tres documentos en su primera ejecución.
- **Cuatro afirmaciones falsas** que el renombrado habría sellado: `ARQUITECTURA.md` describía el canal como «forma
  `linea`, sin cuentas ni configuración | Drivers: sire» —las cuatro partes falsas desde la 4.2— y decía que un
  driver sin `CANAL` se registra y se trata como `legacy`, falso desde la 4.0; `CLAUDE.md` listaba 5 de los 8
  drivers; el glosario del README no tenía fila para ERP y su fila «Registro» era falsa para el PLE; y
  `API-DE-REGISTRO.md` tenía una cuarta tabla de grupos nombrando el driver `asiento_neutral`, muerto en la 3.10.
- **Los diagramas, que ningún test mira.** `puertas-y-api.svg` decía «11 herramientas · 6 recursos» cuando son 14 y
  13, y «hasta la 2.0»: seis mayores de retraso. `arquitectura-colectiva.svg` daba STARSOFT por «próximo» con el
  driver en producción. Y el texto alternativo del README decía «seis destinos» cuando son ocho.

Ninguna salida se mueve: el TXT del SIRE del mes real de 3018 comprobantes sale con el mismo sha256,
`570038c7a40cb4ff`, y el snapshot de CONCAR no se movió ni una celda.

## [7.0.0] — 2026-10-08

Una mayor cobra promesas, y esta cobra dos. **Quien use `contaperu.api` no cambia una línea**; quien importe el
núcleo directamente cambia seis imports, y el mapa está abajo.

### Quitado

- **Los seis atajos que la 6.4.0 dejó en la raíz** al agrupar el núcleo en `tributos/` y `contable/`. Llevaban toda
  la 6.x resolviendo y avisando con `RutaObsoleta`, y `_obsoleto.RETIRO` decía desde la 6.2.0 que desaparecían aquí.
  Es **la primera retirada que se cobra en la mayor siguiente a la que la anunció**: la de la 0.x tardó dos mayores
  y la de `asiento_neutral`, una. `RETIRO` pasa a `"8.0"`.
- De la superficie congelada salen **63 nombres y cuatro módulos** —`contaperu.igv` (22), `.detracciones` (23),
  `.validar` (11) y `.partida_doble` (7)—, de 24 a 20. El fixture se editó **a mano, con el motivo escrito al
  lado**, porque regenerarlo está prohibido para quitar; `comparar_sire` y `resumen` nunca se congelaron.

### Cambiado

- **El `libro` deja de tragarse lo que no entiende.** Era el último bloque del estándar que ignoraba en silencio una
  clave desconocida, y dejaba al lector **más laxo que su propio esquema publicado**, que la rechaza desde siempre
  por su `additionalProperties: false`. Es el mismo agujero que la 4.0 cerró para el comprobante; el CHANGELOG de
  entonces dio por hecho que «faltaba solo el comprobante», y faltaba también el libro.

  Son cuatro claves —`ruc`, `razon_social`, `periodo`, `tipo`— y el rechazo las nombra todas. **Tampoco pasan las
  anotaciones `_`**, y aquí es más estricto que el comprobante a propósito: `$defs.libro` es el único bloque del
  esquema que no declara `patternProperties` para `^_`, así que su sitio es la raíz del documento.

  La prueba de que el silencio costaba algo la dio el script de verificación de esta misma tarde: mandaba `moneda`
  dentro del libro creyendo que la llevaba. No la lleva —la moneda es de cada comprobante— y el motor la tiraba sin
  decir nada. **Si mandabas una clave de más creyendo que el motor la leía, no la leía.**
- `libro_de` deja de repetir el filtro a mano y llama a `Libro.de_dict`: la estrictez podía estar en un sitio y no
  en el otro, y estuvo.

### Cómo migrar

Si usas `contaperu.api`, nada. Si importas el núcleo:

| Hasta la 6.5 | Desde la 7.0 |
|---|---|
| `contaperu.igv` | `contaperu.tributos.igv` |
| `contaperu.detracciones` | `contaperu.tributos.detracciones` |
| `contaperu.validar` | `contaperu.tributos.validar` |
| `contaperu.comparar_sire` | `contaperu.tributos.comparar_sire` |
| `contaperu.partida_doble` | `contaperu.contable.partida_doble` |
| `contaperu.resumen` | `contaperu.contable.resumen` |

El camino corto es **instalar la 6.5.0 antes de la 7.0** y correr tu batería así:

    python -W error::contaperu._obsoleto.RutaObsoleta -m pytest

Ahí las rutas viejas todavía resuelven y cada una te dice la suya. Con una advertencia que conviene saber: **el
aviso sale al USAR el nombre, no al importar el módulo**, así que una línea que ningún test tuyo toque no saldrá.
Haz también un `grep` de las seis.

Del libro: si alguna llamada manda una clave que no es de las cuatro, ahora da `DocumentoInvalido` por las tres
puertas —422 `documento_invalido` por HTTP y por el MCP— diciendo cuál. **Las dos herramientas del MCP que reciben
un libro dicen ahora sus cuatro claves**, porque el esquema que el SDK publica para ese argumento se deriva de la
firma `libro: dict` y anuncia `additionalProperties: true`: un agente que leyera solo eso se llevaría el error.

### Lo que no entra, y es una decisión

**Las claves de la raíz del documento siguen sin validarse**, aunque el esquema sea estricto. Es el mismo defecto
un piso más arriba, y queda fuera porque tiene más radio y una pregunta sin responder: `api.documento_de` ofrece
`**extra` para las anotaciones `_*`, así que el motor podría producir un documento que su propio lector rechazara.
Candidata a la 8.0. Lo que sí se corrigió es la frase de `API-DE-REGISTRO.md` que afirmaba que la raíz ya estaba
protegida y **omitía el libro**, que sí lo estaba en el esquema y no en el código.

### Dos cosas que aparecieron al hacerlo

- **Un test llevaba cuatro versiones verde por el motivo equivocado.**
  `test_el_nucleo_solo_lee_lo_general_y_lo_del_asiento` leía `contaperu/igv.py` y `contaperu/detracciones.py`
  **por su ruta** para recorrerlos, así que desde la 6.4.0 estaba leyendo los ficheros puente —veintitantas líneas
  sin un solo `config.get`— en vez del núcleo. Lo delató el borrado, que le quitó el fichero de debajo. Apuntado a
  `tributos/`, el invariante se cumple igual; pero ahora lo comprueba.
- **`openapi-spec-validator` estaba declarado en el extra `dev` y no instalado**, así que la validación OpenAPI 3.1
  del contrato se saltaba en silencio. Pasa, pero no se estaba corriendo.

Y el **diagrama del recorrido por los módulos no se había tocado desde la 6.4.0**: seguía dibujando los cinco
módulos en la raíz. No lo vigila ningún test.

Ninguna salida cambia: el TXT del SIRE del mes real de 3018 comprobantes sale con el mismo sha256,
`570038c7a40cb4ff`, y el snapshot de CONCAR no se movió ni una celda.

## [6.5.0] — 2026-10-08

Los dos ficheros más largos que quedaban, partidos por donde ya se partían solos. **Ninguna firma cambia y ningún
import se toca**: cada uno es ahora un paquete del mismo nombre cuya fachada reexporta los mismos nombres, así que
no hace falta ni un puente. Es el cierre de la reestructuración.

### Cambiado

- **`contaperu/pipeline/preparacion/`**, de 443 líneas a cuatro ficheros de 198 como mucho, por los cuatro
  comentarios de sección que el propio fichero ya traía: `documento` (del diccionario del estándar al modelo y de
  vuelta), `configuracion` (la configuración efectiva y la imputación de cada documento), `entradas` (lo que llega
  por parámetro: claves previas, un base64, la fecha) y `pasos` (revisar, normalizar detracciones, preparar).
- **`contaperu/asiento/resolucion/`**, de 539 líneas a cinco, y aquí el corte más útil **no estaba marcado**: la
  sección «Clasificación» eran 348 líneas con dos familias intercaladas, las que dicen **qué es** un comprobante y
  las que dicen **qué le falta**. Ahora `clasificacion` solo describe y `requisitos` solo decide que algo falta, y
  el paquete se lee de abajo arriba: `configurado` → `imputado` → `clasificacion` → `requisitos` → `numeracion`.
  `faltas.py` apunta a `resolucion.requisitos`: su docstring dice desde siempre que el catálogo es dato y las
  reglas son código, y hasta hoy las reglas no tenían un fichero que se llamara como lo que hacen.
- **El tope de las claves previas se mudó a `preparacion/entradas.py`**, al lado de la comprobación que lo usa. En
  el fichero único, un test lo cambiaba con un monkeypatch sobre el módulo; partido, morder la fachada cambia su
  reexportación y no el valor que lee `claves_previas_de`, y el test lo dijo en el primer intento.

### Añadido

- **Un test de los tres submódulos que se llaman igual que una función de su paquete** (`asiento.huella`,
  `pcge.adaptar` y ahora `preparacion.documento`). El atributo del paquete tiene que ser la función, porque hay
  código que la llama así; si la fachada dejara de exportar el nombre, el atributo sería el módulo y la llamada
  moriría con «'module' object is not callable». Eso ya revienta ochenta y tres tests, pero ninguno lo decía.

### El acoplamiento, ahora por partes

`tests/fixtures/capas/acoplamiento_pe.json` tenía una línea para `asiento.resolucion` con cuatro módulos peruanos
y otra para `pipeline.preparacion`. Ahora se ve el detalle: `numeracion` **no toca nada peruano**, el PCGE entra
solo por `requisitos`, y de `preparacion` solo `pasos` llega a `tributos`. Es visibilidad y no promesa, así que el
archivo se regeneró a propósito — y mide mejor que antes.

### Cómo migrar

Nada. `from contaperu.pipeline.preparacion import …` y `from contaperu.asiento.resolucion import …` siguen dando
exactamente los mismos nombres, y `contaperu.asiento` reexporta los treinta y siete públicos de `resolucion` como
siempre. Lo único que deja de alcanzarse es lo que esos dos módulos **importaban** y quedaba visible de rebote
—`resolucion.Comprobante`, `preparacion.validar` y compañía—, que nunca fueron suyos; si algo los usaba, se piden
a su módulo de verdad.

El mes real de 3018 comprobantes sale con el mismo sha256 del TXT del SIRE, `570038c7a40cb4ff`, el snapshot de
CONCAR no se movió, la superficie pública pasa sin regenerarse y la foto del MCP tampoco cambia.

## [6.4.0] — 2026-10-08

Lo peruano y lo contable, cada uno en su paquete — y **nadie tiene que cambiar un import**: las seis rutas viejas
siguen resolviendo, avisan con `RutaObsoleta` diciendo cuál usar y desaparecen en la 7.0. Es la última parte de la
reestructuración y la única que mueve módulos de nombre; va en una **menor** porque deprecar no es romper.

### Cambiado

- **`contaperu/tributos/`** reúne lo que el motor sabe de los tributos del Perú: `igv`, `detracciones`, `validar`
  y `comparar_sire`. Son lo que **no cambia con el régimen de renta** del contribuyente —el IGV lo manda su
  propia ley y las detracciones el SPOT—, así que el día que entre un paquete por régimen, estos cuatro se quedan
  fuera: dentro habría una copia por régimen y se separarían solas.
- **`contaperu/contable/`** reúne `partida_doble` y `resumen`: la contabilidad que no depende del país ni del
  régimen. «Debe igual a Haber» no la discute ninguna jurisdicción.
- **`_obsoleto.reexportar` gana el parámetro `que`.** Sin él, el aviso decía «es una ruta de la 0.x», que para un
  módulo que cambia de sitio hoy es falso; el docstring del módulo ya pedía que el texto no supusiera de qué
  clase es lo que cambió, y le faltaba la mitad al mecanismo. `reexportar` llevaba cuatro mayores sin un solo
  usuario, esperando exactamente esto.

**`asiento/` y `pcge/` no se mueven, y es una decisión**: ya son paquetes con nombre propio y una sola
responsabilidad, así que anidarlos no aclara nada; y `asiento/` es de lo que más parchea la rama de
mantenimiento, donde cada fichero movido obliga a traducir el parche a mano. Tampoco `modelo` —lo importan 36 de
los 83 ficheros— ni `configuracion`, que es transversal a núcleo, drivers y pipeline.

### Cómo migrar

Nada, si se usa `contaperu.api`: no cambia ni un nombre. Si se importa un módulo del núcleo directamente,
`contaperu.igv` y los otros cinco siguen funcionando y el aviso dice la ruta nueva. Para verlos todos de una vez:

    python -W error::contaperu._obsoleto.RutaObsoleta -m pytest

### El detalle del puente, que es lo que hace que esto sea una menor

Cada puente declara su `__all__` **construido del diccionario de destinos**, no escrito como literal. Hace dos
cosas a la vez: `tests/test_superficie_publica` lo encuentra —mira `__all__` antes que `vars()`, que en un puente
está vacío a propósito— y `ruff` no se queja de que nombre cosas que el módulo no define, porque las resuelve
`__getattr__` al pedirlas. Sin ese detalle, el test daría «quitar un nombre público es la 2.0» y esto costaría
una mayor. **La superficie pasa sin regenerarse**, que es la prueba de que no se rompió nada.

Y los veinte ficheros que importaban las rutas viejas no se buscaron a mano: los nombró la batería uno por uno,
porque el `filterwarnings` de `pyproject.toml` convierte `RutaObsoleta` en error. Entre ellos, dos que un `grep`
no habría encontrado: un test de `diagnosticar` que lee `validar.py` **por su ruta** para recorrer su AST —con el
puente ahí leía un fichero sin un solo código y su propio `assert` lo dijo— y cuatro imports dentro de una
función, con su indentación.

Ningún driver cambia un byte: el TXT del SIRE del mes real de 3018 comprobantes sale con el mismo sha256 y el
snapshot de CONCAR no se movió.

## [6.3.2] — 2026-10-08

**El archivo de ventas de STARSOFT empieza por `V`, no por la `C` de compras.** Es la misma corrección que
la 6.0.2, que salió antes porque la necesita una instalación en producción fijada en la 6.0.x; aquí llega
para que no vuelva el día que se adopte esta rama, y vuelva en silencio.

La `C` de compras es del manual —«Datos generales»: *el nombre del archivo debe comenzar con la letra C*— y
la demostró un mes real el 7-oct. El manual **no dice nada de ventas**, así que la 6.0 extendió esa misma `C`
al otro libro por simetría y lo dejó escrito como `[por confirmar]` en tres sitios, a la espera de un archivo
de ventas que entrara. Entró el 8-oct, y se llama `V-VENTAS_…`: la simetría era con la letra equivocada.

### Cambios de comportamiento

- **STARSOFT nombra el libro de ventas `V-VENTAS_<periodo>_<RUC>.txt`** (era `C-VENTAS_…`). Lo decide
  `drivers/starsoft/salida.nombre`, que ahora pasa la letra del libro al kit en vez de una `C` fija.
- **Compras no cambia**: sigue siendo `C-COMPRAS_<periodo>_<RUC>.txt`, que es el nombre probado contra la
  máquina desde el 7-oct. Tampoco cambia el resto del patrón —el libro en plural, el periodo, el RUC y el
  `.txt`—: solo la letra de delante.
- Ningún otro driver se mueve. `kit.nombre_de_archivo` no cambia de firma ni de comportamiento: la letra viaja
  por el parámetro `sistema`, que ya existía, con el `union="-"` que ya usaba STARSOFT.

### Cómo migrar

Nada que adaptar en el código que integra el motor. Lo que sí conviene saber: **los archivos de ventas ya
exportados conservan su nombre** —quien los guarde con `C-VENTAS_…` los sigue teniendo así—, y el nombre no
entra en ninguna huella, así que un mes no se marca como cambiado por esto. Volver a exportarlo saca el
nombre nuevo.

## [6.3.1] — 2026-10-08

**La misma corrección que la 6.0.1**, que salió antes porque la necesitaba una instalación en producción
fijada en la 6.0.x. Va aquí para que no se pierda al adoptar esta rama: el fallo vivía en el núcleo, y si solo
se arreglara en la de mantenimiento volvería —y volvería en silencio, porque los casos congelados de aquí
tampoco llevaban un comprobante con el redondeo del emisor—.

`LineaDiario.tasa_igv` lleva la tasa **legal** que cuadra con los importes del comprobante (`igv.tasa_legal`),
no el cociente `igv / base`. El cociente devuelve el redondeo del emisor convertido en porcentaje: una notaría
con base `25.42` e IGV `4.58` —el 18 % exacto es `4.5756`— da `18.0173…`, y STARSOFT escribía `18.02` en su
columna `TASA IGV`, donde su manual pide «el valor fijo del IGV vigente (18)». La tolerancia con la que se
decide es la misma con la que `validar` acepta un IGV: un solo número para las dos preguntas.

**Esto sí cambia un byte de un driver**, al revés que la 6.3.0: la columna `TASA IGV` de STARSOFT. CONCAR y
CONTASIS no se mueven. El detalle entero, los cuatro formatos y el borde de la tolerancia, en la entrada de
la 6.0.1 (rama `6.0.x`).

## [6.3.0] — 2026-10-08

Los tres módulos que mezclaban temas pasan a paquete, **sin que cambie un solo import de nadie**. Es la parte
barata de una reestructuración y conviene saber por qué: partir un módulo en un paquete **del mismo nombre** no
toca la superficie pública si el `__init__` reexporta los mismos nombres — `contaperu.drivers` y
`contaperu.lectores` ya funcionaban así. La prueba de que no se rompió nada es que
`tests/test_superficie_publica.py` pasa **sin regenerarse**, igual que en la 2.0.

### Cambiado

- **`catalogos.py`** (426 líneas) hacía cinco cosas: los códigos de un comprobante, los tributos, el canal y el
  formato del SIRE, el formato del PLE y —desde la 6.1.0— el contribuyente. Ahora son seis ficheros, el mayor de
  143 líneas. De paso se ve lo que tenía dentro sin querer: `ErrorContaperu` está en su superficie pública desde
  que entraron las excepciones del contribuyente, así que se reexporta **a propósito** en vez de desaparecer.
- **`modelo.py`** (466) mezclaba las coerciones de tipo, las dataclasses y la identidad de un comprobante. Las
  coerciones no son modelo: son las utilidades de las que el modelo depende, y ahora tienen su fichero con las
  dos constantes que mandan en todo el dinero —`CERO` y `CENTIMO`— al lado de quien redondea. **`Comprobante` se
  queda entero**: partir una dataclass de cuarenta campos por tamaño dejaría la mitad lejos de la regla que los
  valida. Es el módulo más usado del motor, 36 de los 83 ficheros.
- **`drivers/contrato.py`** (587) tenía cuatro capas: la taxonomía de lo que existe, los protocolos tipados, los
  accesores y el examen. Su docstring de 120 líneas se queda en el `__init__`, que es donde lo busca quien va a
  escribir un driver.

**Los tres que NO se parten, que también es una decisión**: `api/operaciones.py`, `asiento/motor.py` y
`puertas/cli.py` son largos pero tienen una sola responsabilidad. Partir por tamaño un módulo coherente añade un
nivel de indirección y no arregla nada.

### Añadido

- **El test que hace segura una reestructuración**: una ruta de código citada en un documento tiene que existir.
  Encontró trabajo el primer día — `HOJA-DE-RUTA.md` citaba `contaperu/operaciones.py`, `contaperu/formato.py` y
  `contaperu/generar.py` **en cinco sitios**, y esos tres módulos los retiró la 2.0 **cuatro mayores antes**.
  Comprueba que el fichero exista y no el número de línea: una línea que se corre no engaña a nadie.
  El **CHANGELOG queda fuera a propósito**, y es la exclusión que importa: es la bitácora, cita el código que
  había el día de cada versión, y exigirle las rutas de hoy nos empujaría a mentir sobre el pasado. Las carpetas
  también quedan fuera, con su motivo: las que los documentos citan incluyen las **reservadas** (`contaperu/banco/`,
  `contaperu/jurisdicciones/`), que son hitos con su nombre ya escrito.

### Arreglado

- **Tres guardas que llevaban cuatro mayores vigilando el vacío.** `tests/test_frontera.py` filtraba `_compat`,
  `cli.py` y `operaciones.py`, retirados en la 2.0: **tres de sus seis entradas no filtraban nada**, y un filtro
  que nombra algo inexistente parece decir que ese algo existe. `tests/test_capas.py` tenía un test entero —«nadie
  importa las rutas viejas»— que recorría una capa `compat` que **ningún módulo tiene**, así que pasaba vacío
  siempre; y una constante `_DEBAJO` que no usaba nadie.

Ningún driver cambia un byte: el TXT del SIRE del mes real de 3018 comprobantes sale con el mismo sha256, y el
snapshot de CONCAR no se movió.

## [6.2.0] — 2026-10-08

El servidor MCP deja de escribirse a mano. Era el **fichero más grande del repositorio** —619 líneas— y declaraba
una por una sus 14 herramientas y sus 13 recursos, mientras la puerta HTTP se generaba sola desde
`api.OPERACIONES`. El cuerpo no era el problema: **13 de las 14 herramientas eran un `return api.X(...)` de una
línea** y los 13 recursos un `json.dumps` de una línea. Lo duplicado era **el contrato** —la firma, los tipos, los
nombres de parámetro, el `format: date`—, escrito otra vez en anotaciones de Python; y de ahí salió la única
divergencia contable que ha tenido esta puerta, tres herramientas suponiendo CONCAR. Lo decía su propio test:
«dos fuentes para un mismo contrato divergen solas».

Ahora hay una sola. Queda en **328 líneas**, y lo que sigue escrito es lo que de verdad es de esta puerta: el
envoltorio que convierte un archivo en adjunto, el que dice un error como un «problem details» del RFC 9457, el
tipo Python con que se describe cada parámetro y el arranque.

**Lo que ve un cliente no cambió ni un byte**, y no es una promesa: la foto de las 14 herramientas y los 13
recursos —con su texto, su `inputSchema` y sus anotaciones— se capturó **antes** del refactor, se congeló en
`tests/fixtures/mcp/publicado.json` y el test pasó después sin regenerarla. Es la misma prueba que usó la 2.0 para
demostrar que retirar la compatibilidad de la 0.x no rompía a nadie.

### Cambiado

- **Las herramientas y los recursos se derivan de `api.OPERACIONES`.** De cada operación salen su nombre, sus
  parámetros, cuáles son obligatorios y sus valores por defecto — comprobado antes de tocar nada: los 14 ya
  coincidían exactamente con la fachada. Esta puerta solo declara lo que es suyo: el **tipo Python** de cada uno de
  los 15 parámetros (una vez cada uno, no una vez por herramienta), los dos recursos que no sirven JSON, los tres
  que se nombran distinto de su operación y el renombre `lineas` → `asiento`.
- **`Operacion` gana `archivo`**, que declara que una operación devuelve bytes y no solo datos. Hasta aquí las dos
  puertas lo preguntaban con un `if op.nombre == "exportar"` escrito en cada una.
- **El renombre de un parámetro deja de vivir en un test.** `lineas` se llama `asiento` por esta puerta porque para
  un agente «asiento» dice de qué habla; estaba declarado en una constante de `tests/test_servidor_mcp.py`, que es
  un sitio raro para un contrato.
- **Los textos que lee el agente se mudan a `contaperu/api/textos.py`.** No son las descripciones del `api` —esas
  son para quien programa y las publica OpenConta— y nunca lo fueron: son dos corpus paralelos y **nada comprobaba
  que no se contradijeran**. Ahora cada uno tiene un sitio. Son de la familia de `CAMINO` y no de `REGLAS`: nombran
  herramientas concretas, así que quien monte su propia capa de agente no se los lleva.
- **La llamada pasa por la fachada**, `getattr(api, …)` resuelto en cada llamada y no la función guardada. Lo
  destapó un test de la batería, y tiene su motivo: `Operacion.funcion` apunta al módulo interno `api.operaciones`,
  y una puerta habla con `api` y nada más.

### Arreglado

Tres desfases que el refactor dejó ver, los tres del mismo tipo: una promesa que nadie vigilaba.

- **`_obsoleto.RETIRO` decía «6.0» con el paquete en la 6.1.0**, o sea prometía retirar algo en una versión ya
  pasada. Es **exactamente** el fallo que la 4.0 arregló y escribió como regla —«se mueve con cada mayor que cumple
  lo prometido»—, y la 6.0 volvió a caer porque el único test que tocaba `RETIRO` lo interpolaba en el mensaje que
  comprobaba. Pasa a `"7.0"` y entra su guardián en `tests/test_version.py`: el retiro prometido tiene que ser una
  versión que **todavía no ha llegado**.
- **`INTEGRAR.md` prometía «lo que promete la 4.x»** y firmas estables «hasta la 5.0», dos mayores atrás. Es la
  sección que lee quien decide integrar el motor. Ahora dice la 6.x y la 7.0.
- **El guardián que cuenta las herramientas reventaba a partir de 16.** Mapeaba los números a palabras del 6 al 15,
  así que la herramienta número 16 no habría fallado con un mensaje: habría dado un `KeyError`. Llega a 30 y, si se
  pasa, lo dice en una línea.

### Añadido

- **`tests/fixtures/mcp/publicado.json`** y su test: lo que el agente ve, congelado. Vigila que tocar la tabla no
  mueva en silencio los textos ni los esquemas que un cliente del MCP ya está leyendo.


### Retirado

- **`INTEROPERABILIDAD.md`**, la investigación del ciclo contable de setiembre de 2026 (John, 8-oct-2026). Era de una
  primera fase y ya había dado lo que tenía que dar; lo que quedaba vivo **se mudó en vez de perderse**:
  - **las 31 propuestas** van al **§8 de `HOJA-DE-RUTA.md`**, que era su único consumidor real — sus frentes ya
    citaban cada una por número en la columna «Propuesta», así que la tabla deja de ser una remisión a otro documento
    y pasa a vivir donde se usa;
  - **los descartes** van a `ARQUITECTURA.md`, «Lo que no se hace, y por qué», y **con su motivo escrito**: la
    columna remitía a la sección de cada etapa, y eso no sobrevive a retirar el documento. Ahora cada línea se explica
    sola, que es lo que hace falta para que un descarte no se vuelva a proponer cada año.
  Lo que se fue: el ciclo de EE. UU. comparado con el peruano, los modelos de referencia y las etapas. Queda en el
  historial de git, que es donde vive lo que ya no se consulta.
- Y las **veinte remisiones** a sus secciones que quedaban repartidas por `HOJA-DE-RUTA.md`,
  `LIBROS-Y-CUENTAS.md`, `REFERENCIAS.md`, `API-DE-REGISTRO.md`, `README.md` y `CLAUDE.md`. Las dos del **código**
  —`resumen.py` y `api/operaciones.py`, que justifican por qué el motor no convierte monedas— ahora citan
  `ARQUITECTURA.md`. El documento sale también del `sdist` y de los `fechados` de `tests/test_documentacion.py`, que
  lo abría para comprobar que declaraba su fecha: sin esto, la batería **no fallaba, reventaba**.

### Arreglado

- **Dos citas que el guardián de la documentación destapó al mudar la tabla.** `test_documentacion.py` solo vigila
  los documentos vigentes, así que mientras la tabla vivía en investigación nadie la miraba: al llegar a la hoja de
  ruta saltó que la propuesta 22 llamaba «driver `desde_lineas`» a lo que es una **forma** del contrato, y que la 23
  citaba `contaperu/operaciones.py`, un módulo que **la 2.0 retiró**. Es un argumento a favor de que la tabla esté
  donde se lee.

## [6.1.0] — 2026-10-07

El contribuyente entra en el motor, como datos. Para decirle a una empresa del Régimen Especial cuánto paga hacía
falta la tasa del art. 120 de la Ley del Impuesto a la Renta, y para decirle qué libros lleva, el art. 124 — y
**ninguno de los dos estaba**: `RER`, `MYPE`, `NRUS` y `régimen tributario` daban cero resultados en todo el
repositorio. Lo mismo con la fecha: el motor sabía que una compra se anota dentro de doce meses (Ley 29215) y no
sabía cuándo vence el mes.

Las dos cosas entran como **catálogo y no como campo del estándar**, y el motivo es el que decide la arquitectura:
la pregunta «¿qué libros estoy obligado a llevar?» se hace **sin un documento delante** —al dar de alta una
empresa—, y haría falta un libro para preguntar por los libros. El estándar describe un libro de un mes; esto
describe al contribuyente.

### Añadido

- **`regimenes_tributarios`**, recurso y operación: los cuatro regímenes del Perú, y de cada uno la tasa y la base
  de su pago a cuenta, los libros que obliga a llevar —por su **código del PLE**, no por `libro.tipo`— y los topes
  que sacan de él. **Cada bloque cita su propio artículo** y no hay una fuente para toda la tabla, porque en el
  Régimen Especial la tasa es el art. 120, los libros el **124** —no el 124-A, que es la declaración anual del
  inventario— y los topes el 118. `catalogos.validar_regimenes()` se niega a cargar una regla sin cita, como
  `pcge.adaptar`.
  Solo el **Régimen Especial** entra con sus reglas: es el único con su norma leída. Los otros tres se declaran
  `pendiente_de_fuente` y dicen **qué hay que leer** para que entren. Y el cargador exige que un régimen pendiente
  **no traiga ninguna clave de regla**: ese es el test que de verdad protege, porque es por donde entraría mañana
  una tasa de memoria.
- **`cronogramas_de_vencimiento`**, recurso y operación, más `vence_la_declaracion()` y `vence_el_registro()` en la
  librería: cuándo vence la declaración del mes y hasta cuándo se puede atrasar el registro electrónico, por
  periodo y por cada uno de los diez dígitos de RUC, con la columna de los buenos contribuyentes y las UESP. Los
  dos salen de la **misma resolución**, la RS 000281-2022/SUNAT, un anexo cada uno (el I y el II), y **el del
  registro vence antes**: el registro se cierra para poder declarar.
  El anexo agrupa los dígitos de dos en dos y aquí están **abiertos los diez**, que es como llega un RUC: agrupar
  es trabajo que, si lo repite cada ERP, alguno lo hace mal — es la lección del `07` sin el `87` que trajo
  `resumen` en la 3.4.0.
- Dos ficheros de datos con su fuente, `datos/sunat/regimenes.json` y `datos/sunat/vencimientos.json`, y **30 tests
  nuevos**: uno por regla, cada uno con su artículo en el docstring. Los de las fechas van por dos caminos a la
  vez, anclas transcritas a mano de la tabla publicada y las **propiedades del anexo** —los grupos de dígitos, el
  mes de vencimiento, el día que crece con el dígito, el registro que cierra antes—, porque el riesgo real de una
  tabla copiada es un dedo torcido en una de sus 168 celdas y una propiedad lo caza en cualquier fila.

### Lo que NO hace, y por qué

- **No calcula la cuota.** Publica la tasa; la aplica quien integra. Calcular es una regla que emite un número y
  aquí eso entra con su norma **y con su caso real**: un formulario mensual presentado, para contrastar celda a
  celda. Queda como hito C13 de la hoja de ruta.
- **No deduce el régimen.** Superar un tope cambia de régimen a mitad de ejercicio (art. 122), así que en qué
  régimen está cada periodo lo dice quien llama, igual que la fecha.
- **No dice si un mes está en plazo.** Eso necesita el hoy, y el motor no lo tiene: sigue siendo de quien llama.

### El descarte que se acota

`INTEROPERABILIDAD.md` tenía descartados los «calendarios de vencimientos, pagos a cuenta y plazos de
conservación» con un motivo —«el núcleo no tiene reloj ni disco»— que metía **dos cosas distintas en el mismo
saco**. Un reloj es `date.today()`: la respuesta cambia según cuándo lo llames. Un cronograma es una tabla
publicada por resolución: dado un periodo y un dígito devuelve una fecha y no cambia nunca. Es la misma figura que
`validar.PLAZO_ANOTACION_MESES`, que ya vivía en el núcleo con su cita. Lo descartado, acotado y con su fecha,
pasa a ser la pregunta que necesita el hoy.

Con una advertencia que va escrita en el propio fichero: **es la única tabla del motor que envejece.** La
resolución fija los cronogramas en días hábiles y SUNAT publica la tabla resuelta de cada año; derivar un año
pediría el calendario de feriados y de días no laborables, que cambia por decreto. Por eso el motor trae los años
que conoce y **se niega a contestar por uno que no tiene**, diciendo cuáles son, en vez de calcular una fecha de
vencimiento a ojo.

### Cómo migrar

Nada que hacer: todo es aditivo. El MCP pasa de 11 a **13 recursos** y las herramientas siguen siendo 14, así que
un cliente que congele la lista de recursos la actualiza. El estándar **no se mueve** y ningún driver cambia un
byte: el snapshot de CONCAR no se tocó.

## [6.0.0] — 2026-10-07

Lo que STARSOFT destapó al importar su primer mes de verdad. El driver estaba escrito contra la documentación
oficial y nunca lo había subido nadie: el día que se subió, **las dos cosas que fallaron no estaban en ninguna
columna**, sino en cómo se llama el archivo y en si va envuelto.

John intentó cargar un mes de compras y STARSOFT respondió «Error de conversión de datos de carga masiva
(truncado) en la fila 1, columna 2 (PERIODO)», que no habla del archivo y despista: `202609` son seis
caracteres y la columna admite seis. Contra los dos archivos que ese día **sí** entraron, los tres resultaron
gemelos en forma —35 campos, `|`, CRLF, enter final, sin BOM ni TAB, ninguna longitud fuera de rango—. La
única diferencia es que los que entraron iban **renombrados a mano**.

### Cambios de comportamiento

- **El archivo de STARSOFT se llama `C-COMPRAS_<periodo>_<RUC>.txt`** (y `C-VENTAS_…`). La regla es de su
  manual —«Datos generales»: *el nombre del archivo debe comenzar con la letra C*—, estaba escrita en
  `STARSOFT-INTEGRACION.md` desde el 22-sep-2026 y no la aplicaba nadie: el motor usaba su patrón común,
  `STARSOFT_COMPRAS_…`, y por eso el archivo no entraba. Lo de ventas es decisión de John y queda `[por
  confirmar]`, porque el manual solo lo dice de compras.
- **El TXT de STARSOFT ya no viaja dentro de un ZIP.** «Lo que STARSOFT acepta es el TXT»: su pantalla de
  importación pide el archivo de texto. De la 2.3 a la 5.3 se envolvió por parecido con el SIRE, sin un caso
  que lo pidiera. **La respuesta de `exportar` cambia de forma** y es la razón de que esta versión sea mayor:
  donde traía `zip_base64` y `archivo_zip` ahora trae `contenido_base64` y `content_type` (`text/plain`), como
  el CSV y los dos Excel. `texto` sigue estando, porque el tipo es de texto.
- **CONCAR y CONTASIS escriben `COMPRAS_<periodo>_<RUC>.xlsx`**, sin el nombre del sistema delante (John,
  7-oct-2026). **Los dos coinciden**: quien exporte a CONCAR y a CONTASIS el mismo mes y RUC se pisa un
  archivo con el otro, y está asumido — el sistema lo sabe quien llama, que es quien elige el driver.

El **contenido** de los archivos no cambia ni un byte en ningún driver: lo comprueban los casos congelados de
`test_caracterizacion`, cuyo diff es solo de nombres y de la forma de la respuesta, y el snapshot de CONCAR,
que no se movió.

### Añadido

- **Tres tests que fijan lo que costó descubrir**: que el nombre de STARSOFT empieza por `C`, que el de ventas
  también, y que lo que se descarga es el TXT y no un ZIP. Cada uno cuenta en su docstring el error que dio el
  archivo rechazado, para que un refactor que devuelva el driver al patrón común sepa qué está rompiendo.
- `kit.nombre_de_archivo` admite ahora **prefijo vacío** y un separador propio (`union`), que es lo que hace
  falta cuando el sistema de destino impone el nombre. Los demás drivers lo llaman igual que antes.

### Arreglado

- **La reproducibilidad del ZIP volvió a tener quien la pruebe.** La probaba el test de STARSOFT, que lo
  estrenó en la 2.3; al dejar de comprimir se habría quedado sin test, así que se mudó a `test_driver_sire`,
  que es el driver que comprime.

### Lo que NO se tocó, y por qué

Las dos cosas que parecían culpables y no lo eran. Quedan escritas para que nadie las «arregle»:

- **La codificación.** El manual pide ANSI y el motor escribe UTF-8 — y uno de los archivos que STARSOFT
  importó lleva `PAGARÉ ELECTRÓNICO` y `FACTURAS NEGOCIABLES FÍSICAS`, con los bytes `C3 89`, `C3 8D` y
  `C3 93`. El `8D` ni existe en cp1252: ese archivo no es ANSI de ninguna manera y entró igual.
- **La columna 12, `TASA IGV`.** Ese mismo archivo la trae en `0.00` en sus 40 filas de proveedor y entró, así
  que el `0.00` está probado. Sigue sin probarse el `18.01` que sale cuando el IGV del comprobante no da la
  tasa exacta (`7.69 / 42.71`), donde el manual pide el valor fijo; queda anotado en
  `STARSOFT-INTEGRACION.md` y lo destraba un mes que lo lleve.

### Cómo migrar

- **Si descargas el archivo de STARSOFT**: lee `contenido_base64` en vez de `zip_base64`, y `archivo` en vez de
  `archivo_zip`. El nombre ya trae `.txt`, y `content_type` dice `text/plain`. Si solo mostrabas `texto`, no
  tienes que hacer nada.
- **Si guardas o buscas los archivos por su nombre**: los tres drivers contables cambian de nombre. Si
  distinguías CONCAR de CONTASIS por él, ahora hay que llevar el driver aparte: va en la respuesta y en
  `_exportacion`.
- La huella del asiento **no cambia**, así que lo exportado antes se sigue reconociendo.

## [5.3.1] — 2026-10-02

Lo que el campo nuevo de la 5.3 no alcanzó. `imputacion.anulada_por_nota` se cableó donde nacen las líneas
(`motor.lineas_del_comprobante`) y no se propagó a las tres cosas que miran lo mismo, así que el motor exigía un dato
y acto seguido lo ignoraba.

### Arreglado

- **A una factura marcada como anulada ya no se le pide el código del Catálogo 54.** Era el caso de John
  (2-oct-2026): importas la propuesta de compras del SIRE, SUNAT marca unas cuantas con detracción, declaras una
  anulada **y la exportación se seguía negando** hasta inventarle un código. Y el código no servía para nada —puesto,
  el asiento sale idéntico: tres líneas, porque `motor.lineas_del_comprobante` ya había decidido no provisionarla—.
  - **No afloja la regla de la [enmienda 0020](estandar/enmiendas/0020-la-marca-de-detraccion-del-sire.md)**, que
    existe porque «si el contador acepta el txt está consintiendo que tiene detracción». La marca es una declaración
    igual de explícita del mismo contador, y más fuerte: no dice «esta no tiene detracción», dice «esta factura ya no
    existe». La compra marcada por SUNAT que nadie declaró anulada **sigue bloqueada** — 221 de 3018 en el mes real.
  - La exención vive dentro de `comprobantes_sin_codigo_detraccion` y no en `faltantes_para`, donde está el otro
    filtro de este estilo: `sin_efecto_contable` exime de **todas** las faltas, y esto solo de la detracción. A una
    factura anulada se le siguen pidiendo su cuenta, su centro y su sigla, porque da tres líneas y entra entera en el
    registro.
- **`cuentas_del_asiento` vuelve a decir lo mismo que el motor.** Repetía su condición menos la marca, así que una
  factura anulada seguía declarando la cuenta por pagar de la detracción y el PLE pedía su denominación para una
  cuenta que ninguna línea toca. Su docstring dice que «lo que ata las dos listas es un test»: ese test no lo cazó
  porque ninguno de sus casos llevaba la marca, y ahora sí.
- **La configuración con las imputaciones se asigna al revisar.** `con_imputacion` devuelve un dict nuevo y en esa
  ruta el valor de retorno se tiraba, así que `revisar` y `diagnosticar` veían documentos distintos. No se notaba
  porque nada de lo que corría después la miraba.

### Añadido

- **Tres avisos para la factura anulada, y ninguno detiene** (John: «correcto avisar pero no detener»). La marca la
  pone el contador a mano y hasta ahora no dejaba ningún rastro: dos líneas del asiento desaparecían y nada lo decía.
  **Un aviso por factura, nunca dos**: la que tiene su nota en el lote y no está marcada sigue recibiendo el de la
  5.3, que la invita a marcarla; la que ya está marcada recibe ese mismo código con otro texto, porque pedirle que
  haga lo que ya hizo enseña a no leer los avisos; y la marcada **sin** nota en el lote estrena
  `FACTURA_ANULADA_SIN_NOTA`, que es el caso normal —una factura de setiembre anulada por una nota de octubre— y por
  eso no es un reproche: dice lo que pasa.
- **`resumen.anuladas_por_nota`**, al lado de `con_aviso` y `fuera_del_destino`. Se llama así y no `anuladas` porque
  «anulado» ya significa otra cosa en este dominio —la comunicación de baja de SUNAT— y son dos hechos distintos.
  Sale **0 en un registro tributario**, y es correcto: la marca es del asiento, y en el TXT del SIRE el comprobante va
  entero sin cambiar un byte.
- **`AnuladaConDeposito`, `anulada_por_nota` y `comprobantes_anulados_con_deposito` en la superficie pública.** Sus
  nueve hermanas se exportaban y estas tres no, así que quien integra no podía escribir
  `except asiento.AnuladaConDeposito` — justo la guarda que más conviene distinguir, porque no dice «te falta un
  dato» sino «dos hechos se contradicen».

### Cómo migrar

Nada que hacer. Lo único que cambia de comportamiento es que **deja de bloquear** un caso que bloqueaba sin motivo, y
aparecen dos claves nuevas: una en el resumen y un código de observación más, los dos aditivos.

## [5.3.0] — 2026-10-02

Dos cosas que salieron al importar notas de crédito en un CONCAR real (John, 2-oct-2026), con un **SIRE RCE de
setiembre de 2026** delante.

### Cambios de comportamiento

- **CONCAR escribe `NA` en la nota de crédito**, no `NC`: es la sigla con la que nace su Tabla General 06, vista en
  la instalación de John. Queda escrito que **`NC` también existe en esa tabla** —la cabecera de la plantilla oficial
  nombra las dos, «'NC', 'NA' ó 'ND'» en las columnas AA a AE y «'NA' ó 'ND'» en la Z—, así que son dos siglas
  distintas y cuál le toca al tipo 07 es de cada instalación. **La tabla general no se toca**: CONCAR estrena la suya,
  como STARSOFT con su `CC`, así que el `csv` y los dos del PLE siguen con `NC`. A quien ya tenga su sigla configurada
  no le llega; al LEER se aceptan las dos, para que un Excel de ayer no pierda su `tipo_cp`.

### Añadido

- **`imputacion.anulada_por_nota`: la factura anulada por una nota de crédito no provisiona su detracción.** Una
  factura de compra con detracción da cinco líneas y su nota da tres, así que el par no cuadraba y quedaban colgados
  el recorte y la provisión del depósito —137 soles, con los importes del caso real— diciendo que se le debe ese
  dinero al Banco de la Nación por una factura anulada. Marcada, la factura da tres líneas y el par cuadra a cero.
  - **La señal va en la imputación y no en el comprobante**, porque el comprobante es lo que dice el papel y una
    factura impresa no dice que más tarde se anulara. Mismo sitio y mismo motivo que `detraccion_codigo`.
  - **Y SUNAT no lo da, medido**: de las 41 columnas del RCE, **ninguna** distingue las cuatro facturas que tienen
    nota de las otras diecinueve. El enlace existe solo en la fila de la nota, apuntando hacia atrás.
  - **El registro no cambia**: el comprobante sigue entero en el que se declara a SUNAT.
  - **La contradicción se para**: marcada como anulada con su detracción ya depositada, el motor falla diciendo cuál
    es el comprobante, porque suprimir esas líneas esconderría un pago real. Es la primera falta que bloquea sin
    colgar de un requisito del destino, y trae su caso de conformidad.
  - [Enmienda 0023](estandar/enmiendas/0023-la-factura-anulada-no-provisiona-su-detraccion.md).
- **El motor avisa de la factura que tiene nota de crédito**, y es **el primer cruce de dos comprobantes** que hace:
  hasta ahora miraba cada uno solo. Solo cuando la nota anula el total exacto —una parcial es un descuento— y solo
  dentro del lote. Avisa y no decide: la marca manda. Cuatro avisos sobre el RCE real de setiembre.

### Arreglado

- **Un test de la 5.2 era intermitente.** Comparaba los bytes de la exportación, y para CONCAR y CONTASIS eso es un
  `.xlsx`: un ZIP con la fecha dentro. Pasaba si la ida y la vuelta caían en el mismo segundo. Ahora a un Excel se le
  comparan las celdas.
- **Tres imports habían entrado en la superficie pública de `validar`** sin ser nombres que el módulo ofrezca. Esa
  superficie se congela, así que pasan a privados.

## [5.2.0] — 2026-10-02

**Contrastado contra un Libro Diario 5.1 y su 5.3 de mayo de 2026, presentados y aceptados por SUNAT** con sus
constancias. Lo que coincide es casi todo: los **dos nombres de archivo son idénticos byte a byte** y los 21 campos
del 5.1 coinciden en forma uno por uno. Dos filas confirman decisiones recientes con el archivo delante: el **campo 5
va vacío en las 10 579 filas** —la corrección de la 4.2.2 era la buena y la deducción era mala— y el **campo 14
escribe `01/01/0001` en 8 436 de ellas**, que es exactamente el arreglo de la 4.2.1.

Y tres inconsistencias, que es lo que trae esta versión.

### Cambios de comportamiento

- **El PLE conserva la Ñ y las tildes.** El 5.3 aceptado escribe «ALQUILER DE BAÑOS QUIMICOS» con el byte `0xD1`
  —cp1252— y el motor escribía «BANOS»; cuatro de las 725 cuentas de ese mes llevaban Ñ. Cambiarle a SUNAT el nombre
  que el contribuyente le da a su cuenta es elegir por él, que es lo que este repositorio se niega a hacer con el
  número de un comprobante y con la sigla de un tipo, y lo que el 5.3 evita al **exigir** la denominación en vez de
  usar la del PCGE. Un mes con tildes produce desde ahora bytes distintos de los que producía, y el `CONTENT_TYPE`
  pasa a decir `charset=windows-1252`. **Sobre datos ASCII es un no-op exacto**: los golden del 5.1 y del 5.3 dan el
  mismo sha256 que antes.

### Añadido

- **`exportar` usa el bloque `asiento` que el documento traiga, en vez de rederivarlo.** El esquema del estándar lo
  admite de entrada desde la 1.0 y el motor solo sabía escribirlo, así que **no podía releer su propio documento**: lo
  que devuelve `generar_asiento` no entraba por `exportar`. El enlace no se inventa —es `linea.documento.id_externo`,
  que el estándar puso en la línea para esto (enmienda 0009)— y **no se renumera**: el sub-diario y el correlativo
  salen de las propias líneas, así que un ERP con su numeración la conserva.
  - **No es «un asiento desnudo vale»**: los `comprobantes` siguen haciendo falta, porque el 5.1 saca cuatro de sus
    veintiún campos de la cabecera y el del vencimiento no es recuperable de las líneas. Son los dos bloques, que es
    lo que el driver `asiento_contable` ya escribe.
  - Entrar por aquí **no relaja ninguna regla**: el destino exige lo que exige, lo que su formato no lleva sigue
    parando, y el asiento tiene que cuadrar. Dos guardas nuevas fallan en voz alta: una línea sin `id_externo` o con
    uno huérfano, y las líneas de un mismo comprobante no contiguas.
  - Lo medido, sobre los **seis** drivers de asientos y no solo el PLE: mismo archivo byte a byte, misma huella y
    mismo resumen por las dos puertas, incluidos el Excel de CONCAR y el ZIP de STARSOFT.
- **`asiento.indice_de_lineas_dadas`, `asiento.rangos_de_lineas_dadas` y `asiento.LineaSinComprobante`** en la
  superficie pública: la vuelta de `lineas_e_indice_del_libro`, que reconoce las líneas en vez de generarlas.
- **`opciones.codificacion` gobierna las dos ramas de `armar_archivo`**, y `sanear` pliega a ella en vez de a ASCII a
  palo seco. Era el único campo de `Opciones` sin comentario y estaba **muerto justo donde hacía falta**: en la rama
  sin sanear el `cp1252` iba escrito a mano. El plegado va carácter a carácter, porque descomponer la cadena entera
  rompe la Ñ en N más una tilde suelta y cp1252 no tiene esa tilde. El defecto sigue en `ascii` y **el SIRE no se
  toca**: su ASCII tiene un test y un caso real detrás, mientras el del PLE era el defecto del dataclass heredado sin
  que nadie lo decidiera.

### Arreglado

- **El `motivo` del campo 20 del 5.1 decía que faltaba que el motor numerara el CUO del registro**, lo que da a
  entender que es trabajo pendiente del motor. No lo es: dos de sus cuatro partes son el campo 2 y el campo 3 de un
  registro que el motor no produce, y deducirlas del CUO del diario sería afirmar algo que no ha visto. Ahora dice de
  dónde puede venir el dato, y que es **opcional** con su número: en el libro contrastado lo traen 4 187 de 12 094
  líneas y el resto van vacías.
- **La anotación de `ple.fila()`** declaraba un `ComprobanteDelAsiento` y recibe un `Cabecera`; y su docstring decía
  «dos campos salen de la cabecera» cuando son cuatro, con el vencimiento.

## [5.1.0] — 2026-10-02

Dos deudas que la 5.0.0 dejó anotadas, las dos pequeñas y las dos de algo que ya había mordido.

### Arreglado

- **`asiento.lineas_del_comprobante` dejaba escapar un `KeyError` pelado.** Dos de las cuentas que necesita vienen de
  la configuración y no de la imputación —la del IGV y la de la retención de 4ta—, y se leían de dos formas distintas
  en líneas consecutivas: la segunda caía a su valor de fábrica y la primera se indexaba sin red. Con una `cuentas`
  incompleta eso daba `KeyError: 'igv'`, que **no es un `ErrorContaperu`**, así que quien atrapa los errores del motor
  no lo cazaba. Por la fachada no era alcanzable —el pipeline funde `CONFIG_POR_DEFECTO` antes de llamar—, pero la
  función está en la superficie pública y no promete esa fusión. Lo delató su espejo en el diagnóstico,
  `resolucion.cuentas_del_asiento`, que ya era simétrico.
- **El release falla si el tag del estándar no sirve el estándar de esa versión.** Los ficheros del estándar se
  publican por la URL de su tag, `open-accounting-X.Y`, que se mueve a mano y que nada vigilaba. La 5.0.0 se etiquetó
  con ese tag en el commit de la 4.3.0, y como cuatro de los `api/esquemas/*.json` referencian el estándar por esa URL
  —entre ellos `asiento.schema.json`, que declara la salida de `generar_asiento`—, la Release apuntaba por contrato a
  un esquema que **rechazaba lo que el motor devuelve**. La batería no puede verlo: esos `$ref` son URLs y el núcleo no
  sale a la red, así que la comprobación vive en el workflow, que es donde hay tags. Compara los **ficheros** y no los
  commits, que es lo que la hace útil, y cubre los cuatro que viajan en la rueda, incluidos los casos de conformidad.
  `CLAUDE.md` dice ahora el orden: el tag del estándar se mueve **antes** que el de la versión.

## [5.0.0] — 2026-10-01

**El tributo sale del nombre del rol y pasa a su bloque.** Un rol dice QUÉ HACE la línea; cuál es el tributo, cuando
lo hay, lo dice un bloque al lado. Es lo que `detraccion` hacía bien desde la 1.0 y lo que tres valores del catálogo
no hacían: `igv` y `retencion_4ta` metían el tributo —y la categoría— en el nombre, y `detraccion_tercero` nombraba
por su causa lo que es un papel.

| Rol de la 1.0 | Rol de la 5.0 |
|---|---|
| `igv` | **`impuesto`**, con `linea.impuesto = {codigo}` del Catálogo 05 |
| `retencion_4ta` | **`retencion`**, con `linea.retencion = {codigo, categoria}` |
| `detraccion_tercero` | **`recorte`** |

Los otros tres —`principal`, `tercero`, `detraccion`— no se tocan. Con esto el modelo de siete papeles queda
completo: `principal`, `tercero`, `recorte`, `contrapartida`, `tesoreria`, `impuesto` y `retencion`. **No hay ningún
renombrado más previsto.**

**Dos relojes, y solo uno se mueve.** El **paquete** sube a 5.0.0 porque cambia lo que el motor escribe. **El
estándar se queda en `1.0`**: añadir valores a un catálogo y bloques opcionales a la línea es aditivo por su propia
regla de versionado, ningún valor se quita ni cambia de significado, y el esquema gana 35 líneas sin borrar una. Su
tag avanza.

### Cambios de comportamiento

- **Las huellas guardadas dejan de coincidir**, y esto es lo único de esta versión que pide una decisión a quien las
  persista. Se mueven **dos veces, por dos motivos opuestos**, y las dos van en el mismo anuncio:
  1. **El `rol` SALE de la huella**, y esto es lo que de verdad importa. Mientras estuviera dentro, cada corrección
     futura del catálogo de roles invalidaría todas las huellas **en silencio**: no falla, deja de proteger, y
     justo cuando hace falta —el Excel de CONCAR se SUMA al importarlo dos veces—. Sale por el motivo del
     `correlativo` y no por el de la `clase`: no es redundante, es que no es contenido. El mismo asiento con otra
     etiqueta es el mismo asiento. **Desde aquí, ningún renombrado ni valor nuevo del catálogo vuelve a tocarlas.**
  2. **Los dos bloques nuevos SÍ entran.** Una línea de IGV y una de ISC con la misma cuenta y el mismo importe son
     hechos distintos, así que dejarlos fuera podría darles la misma huella.
- **El valor del campo `rol`** cambia en los dos únicos destinos que lo llevan como columna: el **CSV** y el JSON de
  **`asiento_contable`**. Comprobado que la cabecera del CSV no gana ni pierde ninguna columna: normalizando el valor
  del rol, el archivo es idéntico.
- **Código que compare `rol == "igv"`** deja de coincidir. La equivalencia no hay que escribirla a mano: viaja en
  `catalogos_del_estandar()["roles"]["obsoletos"]`.
- **`_obsoleto.RETIRO` pasa de `"5.0"` a `"6.0"`**, sin retirar nada: esta mayor llegó sin ninguna ruta ni alias
  avisando. Es la regla que la 3.10 escribió —una promesa de retiro no sostiene nada si el número que da ya quedó
  atrás— y que se cumple con cada mayor.

### Añadido

- **El Catálogo 05 entra como catálogo de datos, con su fuente.** Era lo único de `catalogos.py` que afirmaba códigos
  de SUNAT sin citar la norma: nueve constantes sueltas, fuera de `FUENTES`, fuera de la fachada y **sin un solo
  test**. Y el agujero no era teórico — la superficie pública congela los NOMBRES y no los VALORES, así que cambiar
  `TRIBUTO_IGV` pasaba verde mientras el lector de XML repartía los importes del comprobante en los campos
  equivocados. La fuente se cerró **leyendo el anexo**: Anexo N.° 8 de la RS 097-2012, con el texto del Anexo II de la
  RS 244-2019. Leerlo trajo dos filas que la deducción no tenía, y una de ellas hacía falta: el **`3000`, Impuesto a
  la Renta**, que es el tributo de una retención de 4ta. Sale por `catalogos_sunat()` con su fuente, y suma
  `TRIBUTO_RENTA` y `CATEGORIA_RENTA_4TA` a la superficie pública.
- **`obsoletos`, el mecanismo con que un catálogo del estándar corrige un valor sin quitarlo.** La regla estaba
  escrita desde la 1.0 y no existía como dato, así que quien integraba no tenía forma de enterarse — y hay
  precedente: el `hacia_donde_va` de los roles anunciaba estos tres renombrados desde la 1.1 y **nunca llegó a la
  api**, porque `catalogos()` no lo propagaba. Ahora cualquier tabla puede llevar `{viejo: {usar, desde, por_que}}`, y
  viaja por la api, por HTTP y por el MCP. Dos diferencias con `_obsoleto.py`, las dos con test: un valor marcado
  **sigue siendo válido al leerlo**, y **no tiene versión de retiro** — no desaparece nunca, porque los documentos ya
  guardados lo llevan dentro.
- **Los dos bloques de la línea.** `impuesto = {codigo}` y `retencion = {codigo, categoria}`, opcionales, con
  `additionalProperties: false`. **Ninguno lleva `tasa`, y es una decisión**: en el repositorio conviven dos
  convenciones sin documentar —`detraccion.porcentaje` es porcentaje y `TASA_IGV` es fracción—, el ICBPER no tiene
  tasa porque es un importe por bolsa, y en la retención el motor no la conoce. Si hace falta, entra con su caso real.
- **Dos tests que STARSOFT no tenía**, que comprueban que sus dos tablas de roles —la que excluye filas y la que las
  ordena— siguen siendo del catálogo vigente.

### Arreglado

- **`estandar/LEEME.md` y `test_huella.py` decían que la huella excluye tres campos**, y eran cuatro desde que la
  enmienda 0021 bajó `medio_pago` a la línea. Ahora son cinco, y LEEME remite a `SIN` en vez de repetir la lista.
- **La enmienda 0021 decía «tres constantes sueltas del lector de XML»** hablando del Catálogo 05. Eran **nueve**, y
  vivían en `catalogos.py`; el lector solo las consume.
- **El borrador de `API-DE-REGISTRO.md` dibujaba el bloque con `"codigo": "igv"`** —el nombre del rol— donde va el
  código del catálogo. Era la confusión que esta versión cierra, escrita en el documento que la propone.

### Cómo migrar

1. **Si fijas una versión** (lo recomendado), no te llega nada hasta que decides subir. Prueba primero la
   pre-release `v5.0.0rc1`, también con `-W error::contaperu._obsoleto.RutaObsoleta`.
2. **Si guardas huellas**, las de antes no van a coincidir. No hay forma de recalcularlas sin el asiento original: lo
   que sí hay es que **esta es la última vez que se mueven por un cambio de rol**.
3. **Si comparas el rol con una cadena**, lee la equivalencia de `catalogos_del_estandar()["roles"]["obsoletos"]` en
   vez de escribirla a mano. Y si lees documentos de terceros, acepta los seis valores: los tres viejos siguen
   publicados y siguen siendo válidos.
4. **Si no tocas el rol** —CONCAR, CONTASIS, SIRE, PLE 5.1, PLE 5.3— no tienes nada que hacer. Comprobado generando
   los archivos con el motor de la 4.3.0 y con el de la 5.0.0: el SIRE, los dos del PLE y STARSOFT salen **idénticos
   byte a byte**, y los Excel de CONCAR y de CONTASIS **idénticos celda a celda**.

## [4.3.0] — 2026-10-01

**El motor escribe el otro libro del par: el detalle del plan contable utilizado.** El grupo 05 del PLE son dos
pares, y hasta ahora el motor solo sabía escribir medio: el Libro Diario 5.1 con sus asientos. Entra el **5.3**, que
son las cuentas que esos asientos usaron, con su denominación.

Y con él entra el dato que el motor no tenía y que **no se puede deducir de nada**: cómo llama la empresa a cada una
de sus cuentas.

### Añadido

- **El driver `ple_plan`**, que escribe el TXT del formato 5.3: 8 campos con palote final, CRLF, una fila por cuenta
  distinta y ordenadas, el periodo en `AAAAMMDD` —con día, a diferencia del `AAAAMM00` del 5.1— y el plan `01` de la
  tabla 17 de SUNAT. Contrastado punto por punto contra el 5.3 que SUNAT aceptó junto al 5.1 del mismo mes.
- **`denominacion_cuentas` en la configuración general**: un mapa `cuenta → nombre`, vacío de fábrica. Es de la
  empresa y no de su formato, así que la misma cuenta se llama igual exporte a donde exporte.
- **La falta `sin_denominacion`**, que se dice **por cuenta y no por comprobante** —como la sigla o el código de
  moneda—, con su lista y su `pedir_a: contador`: es la lista con la que un portal filtra la tabla donde se
  completan. Y el requisito `denominacion` en el contrato de drivers, que solo declara quien lo necesita.
- **`asiento.cuentas_sin_denominacion`** y el caso de conformidad del estándar que la fija.

### Por qué no se inventa el nombre

El motor conoce el nombre de la divisionaria del PCGE —`101` es «Caja»— y **no sirve**: el catálogo llega hasta cinco
dígitos y la empresa desagrega hasta donde quiera, así que de `101101` solo sabría decir «Caja» donde la empresa
escribe «CAJA CHICA M.N.». Escribirlo sería declararle a SUNAT una denominación que el contribuyente no usa, que es la
misma clase de invento que una sigla puesta a dedo. Así que **una cuenta sin nombre para la exportación**, con su
lista, en vez de salir con un nombre que nadie eligió.

### Cambiado

- **Lo que SUNAT impone igual a los dos libros del PLE vive en un sitio** (`drivers/ple/comun.py`): las opciones de
  texto, la oportunidad, las banderas del nombre y el estado. Es la misma convergencia que ya se hizo con la
  nomenclatura `LE…` cuando el SIRE dejó de ser el único libro electrónico.
- **El test que exporta el golden con todos los drivers le da a cada uno lo que exige** en vez de saltárselo, así que
  el driver nuevo se ejerce de verdad.

### Cómo migrar

**No hay que hacer nada.** El driver del 5.1 escribe el mismo archivo, ninguna huella se mueve y el Excel de CONCAR no
cambia una celda. Dos avisos para quien lea la respuesta del motor:

1. **`faltantes` trae una clave más**, `sin_denominacion`, y su lista es de **cuentas**, no de serie-números. Solo
   aparece para un destino que la exija, que hoy es únicamente el del plan contable.
2. **La configuración general trae una clave más**, `denominacion_cuentas`, vacía. Si pintas la pantalla de
   configuración con `describir_configuracion`, aparece sola.

## [4.2.2] — 2026-10-01

**El mapa del PLE deja de ser una deducción y pasa a salir de la norma.** John aportó el **libro oficial de
estructuras del PLE** que publica SUNAT, y leerlo campo a campo corrigió dos cosas que la 4.2.0 había deducido de un
archivo presentado — que es justo lo que la regla «ninguna regla contable sin fuente» existe para evitar.

Nada de esto cambia un byte de lo que el motor escribe: el driver del 5.1 produce el mismo archivo que en la 4.2.1.

### Corregido

- **El campo 5 del 5.1 no es la denominación de la cuenta.** Es el **código de la Unidad de Operación**. Iba vacío en
  las 12 094 líneas del archivo contrastado y de ahí se dedujo —mal— que era la denominación y que el artículo 6 la
  hacía opcional. La denominación **no está en el 5.1 en absoluto**.
- **El formato 5.3 no es el Libro Diario Simplificado.** Es **«Libro Diario - detalle del plan contable utilizado»**,
  y es donde vive la denominación: una fila por cuenta, 725 en el archivo contrastado, en vez de repetirla en cada una
  de las 12 094 líneas. El simplificado es el **5.2**, con su propio detalle de plan en el **5.4**. El grupo 05 son
  **dos pares**, no cuatro formatos sueltos. La 4.2.0 decía lo contrario en su CHANGELOG y en `LIBROS-Y-CUENTAS.md`.
- **`contaperu/drivers/ple/txt.py` usaba `Any` sin importarlo.** No rompía nada en ejecución —`from __future__ import
  annotations` deja la anotación sin evaluar— pero `typing.get_type_hints` sobre ese módulo lanzaba `NameError`.

### Añadido

- **El mapa del formato 5.3** en `datos/sunat/ple_campos.json`, al lado del 5.1, con sus 8 campos y la periodicidad
  que manda SUNAT: «obligatorio en el periodo de enero cada año o cuando se genera el libro electrónico por primera
  vez; en los demás meses se puede optar por generar un libro vacío salvo que el Plan Contable sufra modificaciones».
- **La obligatoriedad de cada campo**, que antes no estaba, y los **códigos de libro completos** del grupo 05
  (`050100`, `050200`, `050300`, `050400`) más el `080200` del registro de compras de no domiciliados.
- **Ya no queda nada `[por confirmar]`** en el mapa, y un test lo vigila: lo que no salga de la estructura oficial no
  se escribe.

## [4.2.1] — 2026-10-01

**El Libro Diario no se inventa un vencimiento.** Primer arreglo del driver `ple`, encontrado al contrastar su salida
contra el archivo real justo después de publicar la 4.2.0.

### Arreglado

- **El campo 14 del 5.1 sale de la cabecera del comprobante y no de la línea.** Cuando un comprobante **no trae fecha
  de vencimiento**, el núcleo la rellena con la de emisión —a CONCAR le vale, porque su columna no puede ir vacía— y
  el driver la escribía tal cual. En un libro que se presenta a SUNAT eso es **escribir un dato tributario que el
  documento nunca tuvo**. Ahora se lee de `Cabecera.fecha_vencimiento`, que conserva la verdad, y donde no hay
  vencimiento va la fecha nula del formato (`01/01/0001`) — como hace el archivo contrastado en 4088 de sus 6446
  filas con comprobante. El núcleo **no cambia**: sigue rellenando, porque el Excel de CONCAR depende de ello, y
  ninguna huella se mueve.

Nada más cambia. Quien no use el driver `ple` no nota esta versión.

## [4.2.0] — 2026-10-01

**Un Libro Diario presentado a SUNAT entró como caso real, y de él salen las dos cosas de esta versión:** el formato
del 5.1 publicado columna a columna, y los dos papeles que al catálogo de roles le faltaban.

El archivo: un Libro Diario del formato 5.1 de un mes, **presentado y aceptado por SUNAT con sus constancias de
recepción**. 12 094 líneas, 1 441 asientos y ninguno descuadrado. Vive solo en `privado/`, que `.gitignore` bloquea;
de él salen conteos agregados y nada más.

**No se movió ni una huella**, el Excel de CONCAR no cambió una celda y el motor emite exactamente las mismas líneas
que antes. Todo lo de esta versión es aditivo.

### Añadido

- **El formato del Libro Diario 5.1, columna a columna** (`datos/sunat/ple_campos.json`), como ya estaba el del SIRE:
  de cada uno de sus 21 campos, de dónde lo saca un driver al escribirlo —o por qué va vacío— y qué hizo con esa
  columna el libro contrastado. Con **los códigos de libro verificados**: `050100` el Diario, `050300` el Simplificado,
  `080100` Compras y `140100` Ventas. Ojo, **no son los del SIRE**, que usa `140400` y `080400`. Se sirve por
  `api.campos_del_ple()`, por `GET /v1/catalogos/ple-campos` y por el recurso MCP `contaperu://catalogos/ple-campos`.
- **Dos roles nuevos, `contrapartida` y `tesoreria`** ([enmienda 0021](estandar/enmiendas/0021-contrapartida-y-tesoreria.md)),
  que nombran dos hechos que el catálogo no sabía nombrar: la otra cara de un hecho que no se le debe a nadie —la
  depreciación acumulada frente a su gasto, la cuenta de destino frente a la `79`— y el dinero moviéndose. De los 1 441
  asientos del archivo, **595 no referencian ningún registro** y ninguno de los dos papeles tenía rol. El catálogo de
  roles pasa a su `1.1`; **la versión del estándar no se mueve**, avanza su tag.
- **`medio_pago` en la línea**, opcional, con el mismo catálogo de SUNAT que ya usaba en el comprobante. Completa el
  bloque que abrió la enmienda 0004, que dejó publicada la tabla y la línea sin ella: el comprobante dice con qué se
  paga la operación y la línea de rol `tesoreria` dice con qué se movió el dinero.
- **`asiento.ROLES_DEL_MOTOR`**, los seis que el motor escribe, al lado de `asiento.ROLES`, que son los ocho del
  catálogo. Es la distinción que entra con esta versión: un driver tiene que **entender** los ocho porque puede
  recibirlos; el motor **emite** seis, porque genera compras y ventas.
- **El driver `ple`**, que escribe el TXT del Libro Diario 5.1: 21 campos por fila con palote final, CRLF, el CUO
  compuesto del sub-diario y el correlativo que el motor ya numera, y el secuencial `M000N` dentro de cada asiento.
  Canal `tributario`, como el `sire`. **Lo que emite es el Libro Diario de los comprobantes del mes, no el libro
  completo**: en el archivo contrastado, 595 de 1441 asientos no vienen de ningún registro —el asiento de destino,
  los pagos, la planilla, la depreciación— y el motor no los origina. Es el mismo límite que tiene el `sire`.

### Cambiado · el contrato de drivers

- **Un driver tributario puede recibir las líneas** (`desde_lineas`), y no solo escribir una fila por comprobante
  (`linea`). Lo pidió el 5.1, cuya fila **es una línea del asiento**: una compra con detracción son cinco filas. Lo
  que la regla protege sigue en pie — un tributario escribe texto para SUNAT, no un Excel ni un JSON.
- **Y recibe correlativos**, que antes decidía la familia: la del `ple` es `registro`, pero su CUO se compone del
  sub-diario y del correlativo. Para los drivers de antes **la condición es la misma**, porque todos los
  `desde_lineas` que había eran ya de familia asiento: no se movió ni un correlativo de los que ya se escribían.
- **Unir las líneas y codificarlas sale al kit** (`kit.armar_archivo`), y la nomenclatura `LE…` de un libro
  electrónico también (`kit.nombre_de_libro_electronico`). Las dos vivían dentro del driver del SIRE, que hasta ahora
  era el único libro electrónico. Una regla que SUNAT impone no puede estar escrita en dos drivers.

### Cambiado

- **`medio_pago` queda fuera de la huella** (`asiento.huella.SIN`, que pasa de tres exclusiones a cuatro). Es la
  promesa que la enmienda 0004 escribió al entrar —«el medio de pago no cambia ningún asiento ni ningún importe»— y
  que hasta ahora se cumplía sola porque el campo vivía en la `Cabecera`, que no se hashea. Al bajar a la línea hay
  que declararlo, o se habría roto sin que nadie lo notara.
- **Dos correcciones de lo que el repositorio creía del formato**, las dos del archivo real: el Libro Diario de
  Formato Simplificado es el **5.3** y no el 5.2, y **la denominación de la cuenta no se llena** —el formato en papel
  la pide, pero el artículo 6 de la RS 234-2006 la hace opcional a quien usa más de cuatro dígitos de subcuenta, y en
  las 12 094 líneas va vacía—.

### Cómo migrar

**No hay que hacer nada.** Ningún valor se quitó, ninguno cambió de significado, ningún campo pasó a ser obligatorio y
las huellas guardadas siguen valiendo. Dos avisos para quien lea el catálogo de roles:

1. **Trae ocho valores y no seis.** Si tu código los recorría esperando seis, ahora hay dos más — y la regla de
   degradación sigue siendo la de siempre: un rol que no conoces se contabiliza con `clase`, `debe_haber` e `importe`.
2. **`igv` y `retencion_4ta` NO están marcados como reemplazados**, aunque el catálogo diga hacia dónde va. Son lo que
   el motor escribe en cada asiento, y lo seguirán siendo hasta una versión mayor. El `hacia_donde_va` del catálogo lo
   explica: el modelo al que va son siete papeles con el tributo en su bloque, y los renombrados entrarán todos juntos
   porque cada uno invalidaría las huellas guardadas.

## [4.1.0] — 2026-10-01

**La propuesta del SIRE dice QUE hay detracción; quien integra dice CUÁL.** Un mes importado de la propuesta —el caso
normal de un estudio contable, porque los XML los tiene el cliente— se exportaba **sin ninguna detracción y en
silencio**. El asiento salía mal: sin la línea de la detracción, la cuenta por pagar al proveedor queda inflada, y
nada decía cuáles eran. El aviso `SIRE_SIN_DETALLE` salía en **todos** los comprobantes por igual, así que no
distinguía al que le falta la detracción del que nunca la tuvo.

Y era peor de lo necesario, porque SUNAT sí lo dice: el **campo 38 del Anexo 8 de la RS 040-2022** trae una `D` en las
filas sujetas al SPOT. El motor lo ignoraba, y `datos/sunat/sire_campos.json` lo tenía anotado como «candidato a
entrar: **espera su caso real**». El caso real llegó: un RCE de verdad, 3018 filas, **221 marcadas**.

Lo que falta para armar la detracción es **una sola cosa, el código del Catálogo 54**: de él salen la tasa (la tabla
del motor) y el monto (`total × tasa`, soles enteros). Y no se inventa —inventarlo escribiría una tasa falsa en el
asiento y un código interno falso en CONCAR—, así que lo pone quien integra, por el canal con el que ya pone la cuenta
contable.

### Añadido

- **El lector del RCE lee la marca** y la guarda como anotación: `detraccion: {"_marca_sire": "D"}`, **sin código**. Es
  la primera que usa la puerta que abrió la 4.0 (las anotaciones `^_` dentro de `detraccion`, enmienda 0019). Solo
  compras: el RVIE no tiene esa columna en ninguno de sus 40 campos.
- **`imputacion` acepta `detraccion_codigo`** (enmienda 0020), junto a `cuenta_contable`, `centro_costo`,
  `cuenta_tercero` y `reparto`. Puesto el código, la detracción nace completa en los seis destinos, con su código
  interno y su sigla, igual que si el comprobante hubiera entrado por su XML. Aditivo: la versión del estándar no se
  mueve, avanza su tag.
- **La falta `sin_codigo_detraccion`**, con su lista de comprobantes y `pedir_a: "contador"`. Es la lista con la que un
  portal filtra la tabla donde el contador los completa.
- **El requisito `detraccion` del contrato de drivers**, que declaran los cinco destinos que escriben un asiento. El
  driver `sire` **no**: el registro tributario no lleva detracción, así que un mes marcado se sigue declarando.

### Cambiado

- **`detracciones.normalizar` conserva las anotaciones `_` al blanquear** una detracción sin código reconocible. Hasta
  la 4.0 se llevaba el bloque entero, y con él la marca: la única prueba de que a ese comprobante le faltaba algo.
  `_tasa_tabla` no sobrevive, y con motivo: es la tasa de un código, y sin código no hay nada que anotar.
- **La CLI tiene tope.** `diagnosticar` imprimía una línea por observación y por comprobante, y unía cada lista en UNA
  línea: sobre el RCE real de 3018 filas eran **3018 líneas del mismo aviso y 36 KB de salida**. Ahora enseña las
  primeras doce y dice cuántas quedan y de qué códigos son. La lista completa sigue entera en la respuesta de
  `diagnosticar`, que es de donde la lee un portal.

### Cómo migrar

1. **Un mes importado de la propuesta del SIRE con detracciones marcadas deja de exportar** hasta que se ponga el
   código de cada una. Es el cambio de comportamiento de esta versión, y es a propósito: antes esos meses salían con el
   asiento incompleto y sin avisar. Lo que hay que hacer son dos cosas: leer
   `diagnosticar(...)["faltantes"]["sin_codigo_detraccion"]` para saber cuáles son, y mandar `detraccion_codigo` en la
   imputación de cada uno. **No afecta a un mes que entró por XML**: ahí el código viene en el archivo.
2. **El TXT del SIRE no se ve afectado**: ese driver no exige la detracción, así que un mes marcado se declara igual.
3. **Si leías `faltantes` esperando un juego fijo de claves**, ahora trae una más. Y `exige` de los cinco drivers de
   asiento trae `detraccion`.
4. **Si imprimías la salida de `contaperu diagnosticar`** y contabas con una línea por comprobante, ahora hay tope.

## [4.0.0] — 2026-10-01

**La base que leen todos es la detracción de SUNAT, y de ahí pasa por cada driver** (decisión de John, 30-sep-2026).
La línea del comprobante llevaba vocabulario de un sistema contable concreto, y el núcleo lo escribía para todos los
destinos: la sigla `DR` —la Tabla General 06 de CONCAR—, el código interno de cinco dígitos —su Tabla General 28— y la
sigla de cada tipo de comprobante. Nada de eso es contabilidad peruana: es cómo numera **un** sistema sus tablas.

Lo que costaba, y no era teórico:

- **STARSOFT nacía con catorce mapeos de CONCAR que nunca leyó.** Escribe el código de SUNAT a propósito —su propio
  comentario lo dice: «el código de SUNAT (`027`), no el interno que CONCAR mapea en su tabla (`02702`)»— y los dos
  campos salían igual en su pantalla de configuración sin hacer nada.
- **El CSV de intercambio escribía códigos de CONCAR.** `02702` en su columna de detracción y `DR` en la del tipo de
  documento: quien lo leyera desde otro sistema tenía que conocer CONCAR para entenderlo.
- **El núcleo inventaba.** Un código de detracción que la empresa no hubiera mapeado salía como el de SUNAT más `01`,
  «el patrón más común» de una tabla ajena. Una conjetura, hecha en el núcleo, contra la regla de que nada se adivina.
- **La línea solo podía llevar la sigla de un destino.** Con dos sistemas sobre el mismo mes, la que escribía era la
  del que se estuviera exportando.

Ahora la línea lleva **códigos de SUNAT** —el Catálogo 54 en la detracción, la Tabla 10 en el documento— y cada driver
traduce al vocabulario de su sistema, en la columna que le toque. Las tres Tablas Generales de la detracción quedan
juntas en `drivers/concar/`: la 06 (la sigla, columna R), la 28 (el interno, columna AI) y la 26 (el área, columna V,
que ya vivía ahí). La traducción de la sigla de un tipo la hace `asiento.sigla_de_tipo`, un nombre nuevo de la
superficie pública, porque un driver legacy de terceros lo necesita.

**El Excel de CONCAR no cambia ni una celda.** Sus 52 casos de snapshot pasan sin regenerarse, con el driver
calculando lo que antes recibía. Es la comprobación que manda en todo el cambio, y por eso el primer commit movió solo
la escritura y dejó el resto en quitar.

**Y la 4.0 cobra la deuda que tres versiones dejaron anotada para ella.** Dos promesas del contrato de drivers decían
«se retira en la 2.0» con el paquete en la 3.10 —el mismo vicio que la 3.10 corrigió en `_obsoleto.RETIRO`: «una
promesa de retiro no puede sostener nada si el número que da ya quedó atrás»—, y había quedado sin barrer en tres
sitios más:

- **La forma `construir` se retira.** Recibía los comprobantes y el driver se armaba el archivo entero, o sea hacía la
  contabilidad: era la del Excel de CONCAR hasta la 0.10 y contradice lo que el contrato promete dos párrafos antes.
- **`CANAL` pasa a obligatorio.** Sin él se adivinaba `legacy`, y de ese canal salen las reglas que el contrato hace
  cumplir. Ningún driver de serie se entera: los siete lo declaran.
- **Se retira el nombre `asiento_neutral`**, con su módulo talón y sus trece nombres congelados. Avisó durante toda la
  3.x, que es lo que `CLAUDE.md` promete. El mecanismo se queda vacío para el próximo renombrado, con su test.
- **`starsoft.proyeccion.voucher` pasa a `correlativo_de_starsoft`**: su columna se renombró el 21-sep-2026 y la
  función no podía seguirla hasta una mayor.
- **`_obsoleto.RETIRO` pasa a la 5.0**, que es la regla que la 3.10 escribió: se mueve con cada mayor que cumple.

**Y el comprobante deja de tragarse lo que no entiende.** `INTEGRAR.md` promete desde hace versiones que «una clave
que el estándar no conoce se rechaza en vez de ignorarse: un dato que se cuela sin error es un dato que se pierde sin
aviso», y la librería hacía lo contrario: la filtraba en silencio. Se encontró probando esta misma versión de punta a
punta, escribiendo `retencion_4ta` donde el campo se llama `retencion`: **el mes se exportó entero sin la línea de
retención de 4ta**, y solo se vio leyendo las celdas del Excel. Además dejaba al motor más laxo que su propio esquema
publicado, que ya rechaza por su `additionalProperties: false`. Ahora el rechazo nombra todas las claves sobrantes y
dice adónde va lo que el motor no entiende: `datos_originales`. La forma estaba ya en el repositorio —`LineaDiario`
rechaza así desde la 1.0— y la promesa hermana, la de la imputación, también se cumplía: faltaba solo el comprobante.

**El estándar gana una pieza, y es aditiva** (enmienda 0019): `$defs/detraccion` admite claves `^_` como ya hacía la
raíz, así que la anotación de la tasa de la tabla pasa a `_tasa_tabla` y **viaja dentro del documento** en vez de
filtrarse al salir. Con el filtro, un documento que volvía a entrar al motor había perdido la tasa con la que se
calculó el monto, y su validación ya no podía avisar de la discrepancia que el motor sí vio la primera vez.
`open-accounting` sigue en **1.0**: lo aditivo avanza el tag, no la versión.

### Cómo migrar

1. **La columna `detraccion_codigo` del CSV lleva ahora `027` y no `02702`, con la misma cabecera.** Es el cambio más
   silencioso de esta versión: no falla, cambia de significado. Si lo lees por nombre de columna, míralo primero.
2. **`detraccion.codigo_interno` desaparece de la línea.** El código de SUNAT está en `detraccion.codigo`; el interno
   de tu tabla lo escribe tu driver (enmienda 0017).
3. **`documento.tipo` y `referencia.tipo` desaparecen de la línea.** El código de SUNAT está en `tipo_cp`, que siempre
   estuvo al lado; la sigla la pone cada driver con `asiento.sigla_de_tipo` (enmienda 0018). La columna `doc_tipo` del
   CSV va vacía.
4. **La huella cambia en TODOS los comprobantes**, porque la sigla entraba en ella —de la línea solo quedan fuera el
   correlativo, la clase y el `id_externo`—. Quien la persista para saber qué ya exportó **deja de reconocer, una vez,
   todo lo anterior**. La de los comprobantes con detracción cambia además por el código interno.
5. **`contaperu.asiento.TIPO_DOC_DETRACCION` ya no existe**: la sigla `DR` es de CONCAR y vive en
   `contaperu.drivers.concar`.
6. **`driver="asiento_neutral"` deja de resolver**, y su sección de configuración también —el error dice adónde se
   movió—. Ojo: **los archivos ya exportados llevan ese nombre dentro**, en `_exportacion.driver`, y eso no lo arregla
   ninguna versión: el alias cubría la entrada, no los datos en disco. Un consumidor que ramifique sobre ese valor
   acepta los dos nombres para siempre.
7. **Si guardaste `detraccion_tipo_doc` o `detraccion_codigos` en la sección `csv` o `starsoft`**, muévelos a `concar`:
   ahí es donde se declaran.
8. **Un driver de terceros** con la forma `construir` o sin `CANAL` deja de cargar, con el error diciendo qué hacer.
9. **`starsoft.proyeccion.voucher` pasa a `correlativo_de_starsoft`.**
10. **Una clave que el estándar no declara, en un comprobante, ya no se ignora: se rechaza.** Si mandabas una de más
    —el nombre equivocado de un campo, o un dato tuyo—, el documento entero se rechaza con `DocumentoInvalido`
    nombrándola. Lo tuyo va en `datos_originales`, que se transporta sin interpretar. Las anotaciones `_` siguen
    valiendo en la raíz del documento, no dentro de un comprobante.
11. Lo que **no** cambia: el Excel de CONCAR, el de CONTASIS, el TXT del SIRE y el TXT de STARSOFT salen idénticos, y
    `open-accounting` sigue en 1.0.

## [3.10.0] — 2026-09-29

**El driver del asiento se llama `asiento_contable`, y las palabras dicen por fin lo que son.** Se llamaba
`asiento_neutral`, y ese nombre describía de qué se libraba en lugar de qué es. «Neutral» se eligió en la 0.7 con un
motivo bueno —distinguir estas líneas de las columnas del Excel de CONCAR, de donde entonces se releían— y con la
misma versión ese motivo caducó: desde que la línea es la fuente y CONCAR una proyección, el adjetivo nombra una
ausencia. Un ERP que elige un destino no busca un asiento neutral: busca **el asiento contable**. Es la salida que
pasa a ser la principal para quien no tiene un sistema contable legacy, así que tenía que decirse sola.

**Nadie se rompe, y eso costó más que el renombrado.** A diferencia de la 1.1.0, cuando este mismo driver pasó de
`open_accounting` a `asiento_neutral` y fue gratis porque nada publicado llevaba el nombre viejo, hoy el paquete está
en PyPI y una aplicación en producción fija su versión. Así que **el nombre viejo sigue resolviendo toda la 3.x y
avisa**:

- `driver="asiento_neutral"` funciona y avisa con `RutaObsoleta` diciendo cuál usar. El alias vive en
  `drivers.ALIAS`, y **a propósito fuera de `DE_SERIE`**: dentro aparecería como un destino más en
  `drivers_disponibles()`, en el recurso `contaperu://drivers` y en la docena de sitios que comprueban la lista de
  destinos. Un alias no es un destino: es la misma salida por su nombre anterior.
- **Las cuatro formas de importar el módulo viejo siguen valiendo**, porque `contaperu/drivers/asiento_neutral/` sigue
  existiendo como talón que reexporta. Un `__getattr__` de paquete habría cubierto solo dos: `import
  contaperu.drivers.asiento_neutral` y `from …asiento_neutral import NOMBRE` necesitan que el módulo exista.
- **La superficie pública no pierde nada**: el talón declara los trece nombres que congeló la 1.0, así que el test de
  superficie pasa sumando el módulo nuevo y sin quitar el viejo. Por eso esto es una menor y no una 4.0.
- Una configuración guardada con la sección `asiento_neutral` recibe el mensaje que dice a qué se movió, en vez de
  «clave desconocida».

Todo se retira en la **4.0** (`_obsoleto.RETIRO`), que es lo que promete `CLAUDE.md`: lo que se retira avisa durante
toda la mayor anterior. De paso, ese `RETIRO` decía «3.0» con el paquete en la 3.9 —un aviso que citaba una versión ya
pasada— y el texto de `avisar` estaba cableado a «es una ruta de la 0.x», que es falso para el nombre de un driver.
`INTEGRAR.md` prometía «la 1.x» en su primera línea y «la 2.x» en su última sección: las dos promesas iban dos mayores
por detrás.

**Y «línea neutral» pasa a ser «línea del comprobante»** (decisión de John, 29-sep-2026), en 56 sitios de prosa. El
sustantivo no cambia porque ya era el correcto —es `linea` en el estándar y `JournalLine` en QuickBooks, Xero y
Merge—; lo que sobraba era el adjetivo. Donde se habla del conjunto de un libro son «las líneas del asiento», que es
lo que son. **No se renombra** `LineaDiario`, ni el valor `VOCABULARIO = "neutral"`: ese sí describe lo que es —las
palabras del estándar frente a las de un sistema legacy—, es un enum publicado, y cambiarlo rompería en silencio a
cualquier driver de terceros que lo declare. El párrafo de `ARQUITECTURA.md` que cuenta de dónde salió la palabra se
conserva, porque es la única fuente escrita de por qué se dijo así.

El glosario del README gana las cuatro palabras sobre las que gira el estándar y que no definía: **asiento**, **línea
del comprobante**, **registro** —con su desambiguación, porque en el contrato es la otra familia de salida: una fila
por comprobante y sin cuentas, no una línea del asiento— y **vocabulario legacy**.

### Cómo migrar

- **Cambia `driver="asiento_neutral"` por `driver="asiento_contable"`** cuando puedas. Mientras no lo hagas funciona
  igual; corre tu batería con `-W error::contaperu._obsoleto.RutaObsoleta` y te sale cada sitio.
- **El formato pasa a `asiento_contable_json`** y el archivo a `ASIENTO_CONTABLE_<libro>_<periodo>_<ruc>.json`. Si
  tienes un script que lo busca por su nombre, es lo primero que mirar. Los archivos ya exportados conservan el
  suyo y su `_exportacion.driver: "asiento_neutral"`: **el alias cubre la entrada, no los datos que ya están en
  disco**, así que un consumidor que ramifique sobre ese valor tiene que aceptar los dos nombres.
- **Ninguna huella se mueve**: va solo sobre las líneas, y ni el nombre del driver ni el del archivo entran en ella.
  Lo que ya importaste sigue reconociéndose.

## [3.9.0] — 2026-09-29

**El documento del estándar se basta, y por eso puede volver a entrar al motor.** El driver `asiento_neutral` escribía
el libro y el asiento, y eso deja preguntas que un asiento no puede contestar. Una compra de 100 gravado más 50
exonerado produce **una sola línea de gasto de 150** —la contabilidad es correcta— y quien recibía el archivo no tenía
forma de separar el desglose ni de comprobar que el IGV de 18 iba sobre 100 y no sobre 150. El nombre del proveedor
viajaba **por accidente**, dentro de la glosa y solo mientras el concepto viniera vacío: con un concepto propio
desaparecía del archivo y el ERP se quedaba con el RUC a secas. Y una nota de crédito revertía bien los importes sin
decir por qué se emitió.

Ahora escribe **los tres bloques que el estándar ya definía** —`libro`, `comprobantes` y `asiento`—, y el bloque nuevo
no inventa nada: sale de la cabecera del índice, que el driver tenía en la mano y descartaba. Cero enmiendas al
estándar y ninguna versión nueva de él, porque un bloque opcional es aditivo. Lo que esto consigue es lo de fondo: el
documento **vuelve a entrar al motor y da el mismo asiento, con la misma huella** —comprobado sobre el mes de los
casos: 39 líneas idénticas, mismos tramos, misma huella—, así que un ERP no necesita haber guardado nada más.

Va siempre y no bajo una opción: un documento que solo a veces se basta obliga a quien lo lee a manejar dos formas y
deja condicional la única garantía que hace útil el formato. **No** lleva `imputaciones`, y también a propósito: el
esquema exige entonces `id_externo` en todos los comprobantes, así que un mes cuyo productor no los puso daría un
documento que falla su propio esquema — quien quiera el asiento idéntico al volver a entrar pasa la misma imputación.
Y no lleva `emisor`: el estándar dice «quién generó este documento», y quien lo genera es la aplicación que llama.

**Para que fuera posible, la cabecera del comprobante tuvo que llevar ya todos sus hechos.** Le faltaban ocho —el
concepto, el vencimiento, el tipo de cambio, los cuatro del comprobante que modifica una nota y la detracción—, con el
argumento de que repetirlos sería tener el mismo hecho en dos sitios porque ya viajaban dentro de la línea. El
argumento se cae en cuanto hay que escribir un comprobante: desde la línea esos ocho **no se pueden recomponer**
—`referencia.serie_numero` va unido por un guion y no hay vuelta fiable, y la cuenta del Banco de la Nación de la
detracción no está en ninguna línea— y sin ellos la validación se detenía en `VENCIMIENTO_FALTA`, `TC_FALTA` y
`NOTA_SIN_REFERENCIA`. La línea responde «qué se asienta» y la cabecera «qué decía el comprobante»: son dos preguntas.

Con ellos dentro, **`Cabecera.como_comprobante()`** produce un `comprobante` que valida contra el esquema publicado.
Dos cosas lo impedían: la `glosa`, que pasa a ser una **propiedad derivada** del concepto —no es un hecho, el estándar
no la declara, y siendo derivada ya no puede discrepar de su fuente—, y la detracción, que ahora se **filtra a las
siete claves del estándar** porque el motor anota además `tasa_tabla` y `$defs/detraccion` la rechaza por su
`additionalProperties: false`. `a_dict()` no cambia para nadie: sigue llevando lo vacío y la glosa.

**Y el comodín de la detracción deja de salir del Perú.** El `999999999` es un apaño de los sistemas peruanos para
llenar una columna obligatoria cuando el depósito todavía no se ha hecho, y se colaba en el vocabulario del estándar:
el flag solo suprimía el código interno y la constancia se resolvía igual para los dos. Un ERP de fuera recibía en
`detraccion.nro_constancia` un vóucher que no existe, sin nada que se lo advirtiera y contra lo que prometía el propio
docstring del driver — y el test que vigilaba ese perfil no lo veía, porque solo mira el documento comodín. Ahora
`asiento.constancia_de` acepta `comodin=False` y entonces no inventa el pendiente ni repite el que venga en el
documento (un comodín guardado de una exportación anterior tampoco es un depósito): **sin depósito, la clave no
viaja**. La constancia de verdad sale igual que antes. Al legacy no se le quita nada: su columna es obligatoria.
De paso, la lista de los dos comodines deja de estar escrita dentro de `estado_de` y pasa a `detracciones.es_comodin`.

**Y la salida que va a ser la principal tiene por fin su snapshot.** CONCAR tiene sus 52 casos vigilados celda a celda
desde la 0.6; esta no tenía ninguno, y lo que parecía serlo engañaba: `lineas_neutrales.json` se genera sin
`vocabulario="neutral"`, así que su contenido es **legacy** —sub-diario, correlativo y la sigla `FT`— y nunca fueron
las líneas del estándar. Pasa a llamarse `lineas_legacy.json`, sin tocar un byte. El nuevo,
`documento_del_estandar.json`, congela el documento entero en ocho casos, cada uno elegido por algo que el asiento por
sí solo no puede contar.

### Cómo migrar

- **La huella del vocabulario del estándar cambia** en los comprobantes con detracción sin constancia, porque la línea
  ya no lleva el comodín. Un ERP que las persista para saber qué importó **deja de reconocer esos comprobantes** y los
  verá como nuevos. La de CONCAR y los demás destinos legacy no se mueve: su snapshot de 52 casos está intacto.
- **El archivo pesa un 48 % más** y eso acerca el tope de 4 MB de las puertas MCP y HTTP: medido con facturas simples,
  de **~2.042 a ~1.381 comprobantes** por llamada. Un mes entre esas dos cifras que hoy pasa, pasará a pedir lotes.
- **Dos claves se llaman `comprobantes`** en el mismo archivo y no son lo mismo: la de la raíz son los hechos de cada
  comprobante —el bloque del estándar— y la de `_exportacion` es su identidad, su tramo de líneas y su huella. La
  segunda se llama así desde la 3.1 y no se renombra.
- **`Cabecera(glosa=…)` deja de aceptarse**, porque `glosa` ya no es un campo. El único constructor del motor es
  `asiento.cabecera_de`; solo afecta a quien construya una cabecera a mano.
- Nada más cambia: los cinco destinos legacy, el TXT del SIRE y la api producen lo mismo, bit a bit.

## [3.8.0] — 2026-09-29

**El formato del SIRE deja de estar repartido en tres sitios que nada obligaba a concordar.** El conocimiento de qué
columna del RVIE y del RCE es cada cosa vivía a la vez en el lector (`POS_VENTA`, `POS_COMPRA`), en los nombres que
`comparar_sire` usa para su informe y en el escritor del driver `sire`. Tres listas paralelas, copiadas a mano del
anexo, que podían separarse sin que nada se rompiera — y el aviso ya había llegado: **tres de las cuatro versiones
anteriores fueron columnas del SIRE mal leídas o ignoradas**. La 3.5.0 es el caso que lo explica solo: `tipo_nota` y
`estado_sunat` estaban en la lista de «referenciales que se ignoran» y resultó que importaban, con cinco filas reales
que SUNAT había dado de baja y que el motor leía como si les faltara el importe.

Ahora hay **una sola fuente, publicada**: `datos/sunat/sire_campos.json` describe las 40 columnas del RVIE y las 41
del RCE, y de cada una dice su número de campo del anexo, el nombre que le da SUNAT, el campo del documento donde cae
—o **el motivo por el que no cae**— y si el TXT de reemplazo la devuelve con dato, presente y vacía, o no la manda.
Se consulta con `api.campos_del_sire()` (recurso `contaperu://catalogos/sire-campos`, `GET
/v1/catalogos/sire-campos`), y es el hermano de `catalogos_api_sire`: aquel describe el CANAL —a qué ruta se sube un
registro— y este el FORMATO. Los dos describen sin ejecutar.

Lo que esto responde, y antes había que leer el código para saberlo: **de las 81 columnas, 63 son campos del
documento y 18 no**, y ninguna de las 18 se pierde —la fila entera del TXT viaja en `datos_originales["sire"]`—. De
esas, ocho son la cabecera del libro o el CAR de SUNAT, y las diez restantes llevan su motivo escrito. Dos van
señaladas como **candidatas a entrar el día que haya un caso real** detrás, que es la única forma en que una regla
entra aquí: la **marca de detracción del RCE** (campo 38), porque el motor ya avisa `SIRE_SIN_DETALLE` y una marca de
sujeción al SPOT sí sería un hecho tributario, y el **valor de operaciones gratuitas del RVIE** (campo 37), porque
una entrega gratuita tiene tratamiento contable propio.

El mapa no puede separarse del código: `tests/test_sire_campos.py` lo confronta con las dos puntas —lo que el lector
lee y lo que el driver escribe, columna por columna— y se comprobó con cinco mutaciones que las cinco lo ponen en
rojo. `comparar_sire` **deriva** de él los nombres de su informe en vez de llevar su propia copia, así que ya no
pueden decir cosas distintas. De paso se corrige un comentario del lector que nombraba tres cosas para cuatro huecos
(los índices 34-36 son el % de participación, el IMB y el CAR original; el 37 es la marca de detracción).

**Y quien integra tiene por fin en un solo sitio quién aporta cada variable.** `INTEGRAR.md` gana la sección que
responde la pregunta que llega siempre —«¿dónde meto lo mío?»— con los cuatro sitios y, lo que faltaba, cuáles
aceptan variables que el motor no conoce: el documento no, porque una clave desconocida se rechaza en vez de perderse
sin aviso; la imputación tampoco, y con su porqué, que es que el motor resuelve la cuenta una sola vez para todos los
drivers; la sección del driver sí, libre y por contribuyente; y `datos_originales` sí, pero solo transporta. Con los
dos caminos para un dato que todavía no existe: al estándar si es un hecho del comprobante, y a `dimensiones` —el
nombre ya reservado, en la imputación y no en el documento— si es una dimensión analítica del entorno.

Nada cambia de comportamiento: el Excel de CONCAR, el TXT del SIRE y los asientos salen idénticos.

## [3.7.0] — 2026-09-27

**Qué le cobraron de IGV a un comprobante deja de deducirse por descarte.** La pantalla del portal miraba cuatro
importes y, si ninguno tenía valor, contestaba «Inafecto» — con un `0.00` al lado. Así es como 460 compras de un mes
real, que informan su importe en la columna de adquisiciones no gravadas del RCE, salían etiquetadas con la palabra
equivocada y un importe que no era el suyo.

### Añadido

- **`igv.clase_de_igv(c, es_venta)`**: qué le cobraron, deducido de los importes. **No se elige, sale de los
  importes**, que es la regla de esta casa desde el 10-sep-2026.

  **No es `destino_igv`, y la confusión cuesta cara**: aquella dice PARA QUÉ se usa una compra —`DG`, `DGNG`, `DNG`—
  y solo tiene sentido si te cobraron IGV. El modelo pone `DG` por defecto a **todo** comprobante, también a una
  compra que no tiene IGV que destinar, así que leer el destino para responder a esta pregunta contesta «gravada» a
  media contabilidad. El aviso llevaba escrito desde la 2.x dentro de un driver
  (`drivers/starsoft/proyeccion.destino_de`, que tuvo que resolverlo por su cuenta); ahora vive en el núcleo, que es
  donde puede mirarlo también quien pinta la pantalla.

  **Los dos libros no dan las mismas clases, porque no informan lo mismo.** En compras: `gravada`, `no_gravada`,
  `importacion` —que se reconoce por la DUA, no por un importe— y `mixto`. En ventas siguen siendo `afecto`,
  `exonerado`, `inafecto`, `exportacion` y `mixto`, porque el RVIE sí separa exonerado de inafecto en dos columnas.
  Llamar «Inafecto» a una compra afirmaría algo que su archivo no distingue.

  Y **devuelve cadena vacía cuando no hay ningún importe**: así declara SUNAT lo que se da de baja, y un comprobante
  en cero no es gravado ni no gravado. Decir cualquiera de las dos cosas sería inventar.

- **`catalogos.CLASES_IGV_COMPRA` y `CLASES_IGV_VENTA`**, con el nombre en castellano de cada clase, y las dos salen
  por `catalogos_sunat()`: el vocabulario de la pantalla no se escribe dos veces. La cadena vacía no está en ninguna
  de las dos, a propósito.

- **`igv.aplicar_no_gravado(c, importe, campo)`**, hermana de `aplicar_igv` y `aplicar_total`: la persona escribe UN
  importe y el motor recoloca la base, sin tocar el total ni el IGV. Existe porque **una compra mixta no se podía
  corregir**: el formulario ofrecía `exonerado` e `inafecto`, que en el RCE no existen, y escondía
  `valor_no_gravado`, que es el único que sí. Poner cero **suelta** el campo declarado (`None`), por lo mismo que lo
  hace `aplicar_igv`: un cero declarado ganaría sobre el desglose.

### Ojo al integrar

«Mixto» significa dos cosas a dos centímetros y conviene no cruzarlas: en la clase de IGV es «lleva importes con y
sin IGV», y en `destino_igv` el `DGNG` es «la compra se usa para ventas con y sin IGV». Qué te cobraron, y para qué
lo usas.

## [3.6.0] — 2026-09-27

**Un descuento dentro de «otros conceptos» deja de sumarse como si fuera un cargo.** En el mismo registro de compras
real de la 3.5.1, seis facturas de grifo y de peaje seguían sin cuadrar: traían el campo «Otros conceptos, tributos y
cargos» **en negativo**, que es como SUNAT informa un descuento global que no forma base. El motor guardaba el valor
absoluto —el signo no es parte del dato— así que sumaba donde había que restar. Y no era solo un aviso feo: el TXT que
este motor genera escribía **+13.40 donde SUNAT tiene −13.40**, una diferencia real en un archivo que se declara.

### Añadido

- **`dscto_otros`** en el comprobante (enmienda 0016): la parte de `otros` que el registro informa en negativo. Va en
  **positivo, como todo importe** —no se rompe la regla de la primera línea del esquema, que es lo que permite que el
  signo de una nota de crédito lo ponga el driver de salida— y **resta del total**. Ahí se separa de `dscto_base` y
  `dscto_igv`, que con el mismo prefijo no mueven el total.

- **`Comprobante.otros_neto`**, que es `otros − dscto_otros`: la columna tal como la lleva el registro, que solo tiene
  una. La usan el TXT del SIRE, el registro de CONTASIS y el cálculo de la base a partir del total; sin ella, cada
  sitio habría rehecho la resta a su manera, que es exactamente lo que causó el fallo de la 3.5.1.

### Cómo se decide que un negativo es un descuento

Por **signo contrario al del total**, no por ser negativo a secas: en una nota de crédito *todos* los campos vienen
negativos porque lo es la operación entera, y ese signo ya lo pone el driver al escribir. Tomarlo por descuento
invertiría la nota. La regla se comprobó sobre las 1116 filas del registro real: sus dos notas de crédito traen esa
columna en `0.00` y las seis facturas con descuento la traen contraria al total.

**Resultado medido sobre ese mes:** `TOTAL_NO_CUADRA` pasa de **460 a 0**, y el TXT regenerado contra el archivo de
SUNAT da **1116 comprobantes en los dos, ninguno de más ni de menos, y ni una diferencia en el campo 24** — ni en
ningún otro campo de importe.

## [3.5.1] — 2026-09-27

**Una compra cuyo importe va en la columna de adquisiciones no gravadas deja de avisar «no cuadra».** En el registro
de compras real de un contribuyente, **460 de 1116 filas de un solo mes** —el 41 %— salían observadas con
`TOTAL_NO_CUADRA` y un esperado de `0.00` teniendo total. El aviso se delataba solo: enumeraba «no gravado» entre los
sumandos y era justo el que no sumaba.

### Corregido

- **El total se comprueba contra `adquisiciones_no_gravadas`, no contra `exonerado + inafecto`.** Los dos registros de
  SUNAT no informan lo mismo: el **RVIE** separa lo exonerado (campo 19) de lo inafecto (campo 20) y el **RCE** tiene
  **una sola columna**, «Valor de las adquisiciones no gravadas» (campo 21), que no dice cuál de los dos es — por eso
  el lector la deja en `valor_no_gravado` en vez de inventar el desglose. `validar` era **el último sitio del motor con
  esa cuenta escrita aparte**: el driver del SIRE, el registro de CONTASIS y la cabecera del asiento ya usaban la
  propiedad del modelo. Para cualquier otro origen —ventas, XML, PDF, IA o dictado— es **equivalente exacto** y ningún
  comprobante cambia de veredicto.

  **Lo que salía por la puerta siempre estuvo bien**, y esto es solo el cartel: la línea de gasto del asiento usa
  `total − IGV`, no `base_gravada`, y el TXT del SIRE ya escribía el campo 21 con la propiedad correcta. Comprobado
  contra el archivo de SUNAT de ese mes: 50 comprobantes en los dos, **ninguna diferencia en importes**, y el TXT sale
  byte a byte idéntico antes y después.

- **El campo 21 en cero ya no se declara.** Llega como `"0"` en toda compra gravada, y la cadena `"0"` es verdadera:
  el comprobante quedaba con `valor_no_gravado = 0.00` en vez de `None`. Declararlo en cero significa «lo no gravado
  aquí es cero» y **gana** sobre el desglose, así que se habría llevado por delante lo que alguien escribiera luego.

- **Corregir el IGV o el total de una compra no gravada ya no la descuadra.** `aplicar_igv` mandaba los importes a
  `inafecto` sin mirar el campo declarado —dos verdades a la vez— y `aplicar_total` los hacía caer en `base_gravada`,
  que convertía una compra no gravada en **gravada sin IGV** y contaba el importe dos veces. Ahora los dos llevan lo no
  gravado al campo que usa el libro, y `valor_no_gravado` entra en `PRINCIPALES` para poder absorber el total.

### Documentación

- `estandar/LEEME.md` estrena la fila de `valor_no_gravado` en «Campos que conviene mirar dos veces», con lo que de
  verdad importa: **nulo no es cero**, y el total se comprueba contra la decisión, no contra la suma de los tres.
- `API-DE-REGISTRO.md` decía que el importe no gravado «va en `inafecto`». Es cierto **al dictar**, y era la mitad de
  la historia: ahora explica los dos libros y cuándo aparece `valor_no_gravado`.

## [3.5.0] — 2026-09-26

**Un comprobante que SUNAT da de baja deja de parecer uno al que le falta el importe.** El motor leía la propuesta del
SIRE y descartaba dos de sus columnas —por qué se emitió una nota y qué dice SUNAT del comprobante—, así que no había
forma de distinguir un comprobante dado de baja de uno incompleto. Con un registro de ventas real de 52 filas ya
declarado: cinco venían con **todos** los importes en cero, tres facturas y dos notas de crédito, y eran exactamente
los cinco marcados con «Est. Comp» = `2`, con el tipo de cambio también en cero y sus correlativos en medio de la
serie. El motor les pedía cuenta contable —que a un comprobante dado de baja no se le pone— y, con cuenta puesta, los
escribía al Excel como dos líneas de asiento a `0.00` con su número de vóucher gastado.

### Añadido

- **`tipo_nota`** en el comprobante (enmienda 0014): por qué se emitió una nota de crédito o de débito. **El dato ya
  entraba y se tiraba**: el lector de XML lo leía de `cac:DiscrepancyResponse/cbc:ResponseCode` y lo dejaba en
  `datos_originales`, y la columna del SIRE se descartaba —estaba hasta en el fixture de pruebas del repositorio—.
  Ahora entra como hecho del documento, se puede dictar y llega a la cabecera del asiento.

- **`estado_sunat`** en el comprobante (enmienda 0015): lo que SUNAT dice del comprobante en su propio registro. Es
  campo del **sistema** y no del documento, porque no lo dice el papel —ninguna factura impresa lleva un «Est. Comp»—,
  y el efecto es el que se quiere de una API de registro: **nadie puede dictarle al motor que SUNAT dice algo de un
  comprobante**. **Se transporta verbatim y no condiciona ninguna regla**: la norma lo llama referencial y **no publica
  su tabla de valores**, así que traducirlo sería inventarle el significado. Hay un test cuyo único trabajo es ponerse
  rojo si alguien lo intenta.

- **`motivos_nota_credito` y `motivos_nota_debito`**, los Catálogos 09 y 10 del Anexo N.° 8, con su fuente, en
  `catalogos_sunat` (API y recurso MCP). **Son dos tablas porque los códigos colisionan**: el `01` es «anulación de la
  operación» en el de crédito e «intereses por mora» en el de débito. `motivos_de_nota(tipo_cp)` es el único sitio
  donde se decide cuál le toca a un comprobante, y se apoya en las listas completas: mirar solo `("07", "08")` dejaría
  al 87 y al 88 sin catálogo **en silencio**, que es la forma exacta del fallo que cuenta la cabecera de `resumen.py`.

- **`asentar_sin_efecto_contable`** en la configuración general, apagado de fábrica: lo que no mueve dinero —total, IGV
  y retención en cero, y sin detracción— no pide cuenta ni centro, no gasta número de vóucher y no produce líneas de
  asiento. **Y sigue saliendo en el registro que se declara a SUNAT**, porque el asiento es una cosa y el registro es
  otra: el correlativo necesita su fila, que es justo por lo que SUNAT los declara en cero en vez de quitarlos. Quien
  integre un ERP y quiera esas líneas las recupera con esa clave.

  **Decide por el importe y no por el estado**, y eso es mejor y no solo más prudente: funciona igual si SUNAT cambia
  el código, y atrapa además el comprobante en cero que llegue de un XML, de una foto o dictado por un ERP, que no
  trae estado ninguno.

- **`totales.sin_efecto_contable`** en `diagnosticar`: su propia casilla, no dentro de `fuera_del_destino`, que
  significa otra cosa —«este destino no lleva ese tipo de comprobante»—.

- Tres avisos: **`TIPO_NOTA_DESCONOCIDO`** (el código no está en el catálogo que le toca), **`TIPO_NOTA_NO_APLICA`**
  (un comprobante que no es nota trae motivo) y **`TOTAL_CERO_EN_LA_PROPUESTA`**. Los dos primeros con el criterio de
  `MEDIO_PAGO_DESCONOCIDO`: avisan y **el valor se respeta**. Lo que **no** existe es un `TIPO_NOTA_FALTA`: una nota
  sin motivo no es un defecto, porque el campo no viaja en el archivo y el propio TXT que este motor genera lo manda
  vacío.

### Cambiado

- **`IGV_NO_CUADRA` y `TOTAL_NO_CUADRA` dejan de bloquear cuando el comprobante viene de la propuesta del SIRE.** Es
  lo primero que tiene que leer quien integre. El caso: la propuesta traía una nota de crédito con la base sin declarar
  —base 0, IGV 4 546.31, total 29 803.61— y con ese único comprobante el mes entero no salía por **ningún** destino,
  porque `salida.generar` mira los errores antes de saber a dónde vas. Y el TXT que se negaba a escribir era idéntico
  al que SUNAT ya tenía declarado. El motor no es el auditor de lo que la Administración aceptó: corregir la copia no
  cambia el registro, y el arreglo de verdad es que el emisor emita otra nota. **En un XML, un PDF o un dictado sigue
  siendo error**, porque ahí sí se corrige antes de declarar. Los códigos no cambian de nombre; cambia el nivel, y el
  texto dice por qué no bloquea.

- **`TOTAL_CERO` deja de callarse en las notas.** Llevaba un `and not c.es_nota` desde el commit inicial del núcleo,
  sin test que lo defendiera ni motivo escrito, y por él dos de los cinco comprobantes en cero del mes real salían
  `estado="ok"` sin una sola palabra.

- **El comparador reconoce el tipo de cambio `0.000`.** SUNAT escribe el TC de un comprobante en soles como `1.000` si
  es normal y `0.000` si lo da de baja; el archivo de reemplazo lo manda vacío. Los tres dicen lo mismo y `_norm` solo
  conocía dos, así que un mes con comprobantes dados de baja cantaba una diferencia por cada uno **en un campo que
  rellena la propia Administración**. Con esto, el TXT que el motor genera del mes real sale **sin una sola
  diferencia** contra lo declarado, en las 52 filas: antes había cinco y todas eran esta.

- `catalogos.NOTAS` pasa a **derivarse** de `NOTAS_CREDITO` y `NOTAS_DEBITO`, que son nuevos: dentro de `catalogos` ya
  no se pueden desacordar, y que no se separen de las de `modelo` lo vigila un test, porque los dos módulos son hojas
  y no se importan entre sí.

### Corregido

- El Excel de CONCAR reventaba con un `ValueError` a medio archivo cuando un comprobante no traía correlativo:
  `_numero` hacía `int(correlativo[2:])`. Sin número no hay desborde que calcular, y desde esta versión un comprobante
  sin correlativo es un caso legítimo y no un error.

### El estándar

Sigue en **`open-accounting 1.0`** —dos campos opcionales nuevos no suben la versión— y **el tag
`open-accounting-1.0` avanza**. Seis casos de conformidad nuevos; ninguno de los 27 anteriores cambia de veredicto.

## [3.4.0] — 2026-09-26

**Sumar un libro deja de ser trabajo de cada aplicación.** El motor sabía armar el asiento de un mes y decir qué le
faltaba, y no sabía decir cuánto era: lo único que sumaba dinero era el `resumen` de una exportación —privado, y dentro
de la respuesta de `exportar`—, así que para saber cuánto compró un RUC en agosto había que generarle un archivo, y
`base_gravada` no se agregaba en ningún punto. Quien integraba el motor lo escribía por su cuenta, y ahí se vio por qué
no era suyo: la primera aplicación que lo hizo se quedó con el `07` donde el motor dice `("07", "87")`, así que una nota
de crédito de no domiciliado **le sumaba en vez de restarle** y el total cuadraba con su propia tabla.

### Añadido

- **`resumen(documento, agrupar_por="")`** (`POST /v1/resumen`, herramienta `resumen`): base gravada, IGV y total de un
  libro, **cada moneda por su lado**, y con `agrupar_por="contraparte"` también por proveedor o cliente, de más a menos
  y agrupados por su documento. **No recibe driver ni configuración**, y esa es la diferencia con el
  `resumen_por_contraparte` de `diagnosticar`: aquello es lo que iría a ESE destino —filtra lo que no lleva y cuenta las
  duplicadas—, esto es el libro.

  `recuento` trae cuatro números que **no se solapan y suman `recibidos`**: lo excluido no es del libro y lo duplicado no
  va a ningún archivo, así que ninguno suma, pero son dos cosas distintas. Nace así porque la misma palabra significaba
  dos cifras según quién la leyera: en el resumen de una exportación «comprobantes» son los que salieron, y en la
  pantalla de un SaaS, los que no están excluidos.

- **`por_cuenta(lineas)`** (`POST /v1/por_cuenta`, herramienta `por_cuenta`): el pre-mayor, hermana de `cuadrar` —misma
  entrada— y con el **cuadre por moneda**, que dice algo que el global no puede: dos monedas cuyos descuadres se
  compensan salen cuadradas en el total y descuadradas cada una. Lo suma `partida_doble.cuadra` sobre cada montón, así
  que el pre-mayor y el cuadre no pueden discrepar por construcción.

  `roles` va **en plural**: con una detracción, la cuenta por pagar hace dos papeles en el mismo asiento —`tercero` y
  `detraccion_tercero`—, y quedarse con el primero esconde el segundo. El importe está; lo que faltaba era saber de qué
  era cada mitad.

- **`campos_del_comprobante()`** (`GET /v1/campos/comprobante`, recurso `contaperu://campos/comprobante`) y las tres
  tuplas de `modelo` que lo sostienen: qué campos los pone el **documento**, cuáles el **sistema** que lo produce y
  cuáles la **revisión**. Es lo que una puerta de entrada necesita para saber qué acepta de quien escribe, y su caso es
  concreto: quien la escribió a mano se dejó cinco campos que su propia base ya guardaba —los dos descuentos, el ICBPER,
  el valor no gravado y el destino del IGV—, que se perdían sin error y sin aviso. Los tres tramos cubren el comprobante
  entero y no se solapan, y un campo nuevo que nadie reparta deja el test rojo.

- **`REGLAS`**, en `contaperu.api`: las reglas del dominio **sin nombrar ninguna herramienta**, para que quien monte su
  propia capa de agente encima del motor se las lleve sin decirle a su modelo que llame a un `leer_xml_ubl` que no
  tiene. `INSTRUCCIONES` las sigue incluyendo y **no cambia lo que dice**; ahora vive en `api.instrucciones`, así que un
  integrador ya no tiene que importar una puerta entera para leer un texto —y `from contaperu.puertas.servidor_mcp import
  INSTRUCCIONES` sigue valiendo—.

- **`modelo.NOTAS_CREDITO`, `NOTAS_DEBITO` y `NOTAS`**: la regla que `es_nota_credito` tenía dentro, con nombre. **Son el
  07 y el 87**, y tener un nombre que citar es lo que permite que la próxima aplicación lo pregunte en vez de deducirlo.

### Cambiado

- `diagnosticar` dice en su docstring y en el esquema de su respuesta **qué es y qué no es**
  `resumen_por_contraparte` —lo que iría a ese destino, no el resumen del libro— y a quién preguntarle el otro. **Su
  cifra no cambia.**
- `INTEGRAR.md` parte en dos la fila «Reportes y análisis» de la tabla que decide de quién es cada herramienta:
  **elegir las filas es tuyo; la aritmética de un libro, no.** La pregunta sigue siendo «¿necesita TUS datos?», y para
  un resumen la respuesta es no: necesita los datos que le pasas, como `cuadrar`.
- `INTEROPERABILIDAD.md` aclara su descarte: lo descartado es **convertir** monedas dentro de un resumen, no informar
  cada moneda por su lado.

### Cómo migrar

**Nada que adaptar.** La api pública solo crece, ninguna respuesta existente cambia de forma y ningún archivo se mueve:
los snapshots de los seis destinos salen idénticos. Dos avisos para quien lea la respuesta del MCP: hay **catorce**
herramientas y **nueve** recursos.

## [3.3.0] — 2026-09-25

**Con qué se pagó una operación deja de ser un misterio.** Entra el catálogo de medios de pago de SUNAT y, con él,
el campo que llevaba desde el 12-sep-2026 reservado en el estándar esperando una decisión.

### Añadido

- **El catálogo de medios de pago de SUNAT** (`catalogos.MEDIOS_PAGO`, y en `catalogos_sunat` por la API, la puerta
  HTTP y el recurso `contaperu://catalogos/sunat`). Son los **22 códigos** del Anexo 3 de la RS 169-2015/SUNAT —la
  que aprueba la versión 5.0.0 del PLE—, que son los medios de pago del artículo 5 de la Ley 28194, la de
  bancarización.

  Hasta hoy el motor **escribía un medio de pago que nadie sabía leer**: `contasis.medio_pago` vale `001` de fábrica
  y sale en la columna AN de su registro de ventas, sin que existiera en ninguna parte un mapa que dijera qué es
  `001`. Y el catálogo se gana su sitio con un caso concreto: la primera lista que llegó traía tres filas y decía
  que `005` era «tarjeta de crédito» —en el anexo `005` es **tarjeta de débito** y la de crédito emitida en el país
  es `006`—. Un valor publicado no se cambia de significado después, así que los 22 quedan congelados en
  `tests/test_catalogos.py`, con un test que solo comprueba esas dos tarjetas.
- **`medio_pago` en el comprobante** ([enmienda 0004](estandar/enmiendas/0004-medio-de-pago.md), que pasa de
  `reservada` a `final`). Es un campo **opcional** de tres dígitos, y lo que le faltaba no era un caso sino una
  decisión: si es dato de cada documento o un valor del contribuyente. **Las dos cosas** (John, 25-sep-2026): manda
  el del documento, y el de la configuración del sistema contable es el respaldo para cuando el documento no lo
  dice, que es lo normal hoy. Así queda abierto a cualquier ERP sin romperle nada al que ya exportaba.

  No es `condicion_pago`, que dice **cuándo** se paga; este dice **con qué**. No entra en ninguna línea, ni en
  ninguna cuenta, ni en la huella del asiento, y **sí llega a la cabecera** (`asiento.Cabecera.medio_pago`), que es
  la regla que impide que el próximo driver descubra que el dato se cayó por el camino.
- **Un aviso, `MEDIO_PAGO_DESCONOCIDO`**, para el código que no está en el catálogo. **Aviso y no error, y el valor
  se respeta**: el medio de pago no cambia ningún asiento ni ningún importe, así que un código que este motor
  todavía no conoce —SUNAT puede añadir uno— no puede impedirle a nadie cerrar su mes. La **forma** la cuida el
  esquema (tres dígitos); el **significado**, el catálogo.
- **Tres casos de conformidad** del esquema (27 en total), para que un ERP compruebe el campo sin escribirle a
  nadie: uno válido, uno con un código que el catálogo todavía no tiene —válido a propósito— y uno sin forma de
  código.

### Cambiado

- **El registro de ventas de CONTASIS escribe el medio de pago del DOCUMENTO** cuando lo trae (columna AN), y el
  del contribuyente cuando no. Hasta la 3.2 solo existía el segundo, porque el estándar no tenía dónde poner el
  primero.
- **Un catálogo se nombra por lo que ES, nunca por su número de tabla** (John, 25-sep-2026). Cada anexo de SUNAT
  numera las suyas empezando por 1, así que al entrar los medios de pago pasó a haber **dos «Tabla 1»** en el mismo
  archivo, a seis líneas de distancia: la de documentos de identidad (Anexo 1 de la RS 112-2021) y la de medios de
  pago (Anexo 3 de la RS 169-2015). El número suelto no identifica nada —y además puede cambiar con la siguiente
  resolución, mientras que lo que el catálogo es, no—.

  Así que los comentarios y las descripciones dicen «tipo de documento de identidad» y «tipo de medio de pago», y el
  número se queda **solo dentro de la `fuente`**, que es la cita de la norma y donde hace falta para encontrarla, con
  su asunto siempre al lado. Toca `catalogos.py`, `modelo.py`, `asiento/indice.py`, el esquema del estándar y el de
  la respuesta.

### Cómo migrar

La API pública no cambia y **ningún archivo se mueve** por sí solo: un documento que no traiga `medio_pago` produce
exactamente el mismo Excel, el mismo TXT y la misma huella que en la 3.2. Lo que cambia es de quien empiece a
mandarlo: su registro de CONTASIS llevará el del documento en lugar del configurado.

Dos avisos para quien lea la respuesta del motor: el documento anotado trae ahora `medio_pago` en cada comprobante
—vacío cuando no se sabe, como `condicion_pago`—, y `catalogos_sunat` trae una clave más, `medios_pago`.

### Añadido

- **La Tabla 1 de SUNAT, «Tipo de medio de pago», entra como catálogo** (`catalogos.MEDIOS_PAGO`, y en
  `catalogos_sunat` por la API, la puerta HTTP y el recurso `contaperu://catalogos/sunat`). Son los **22 códigos**
  del Anexo 3 de la RS 169-2015/SUNAT —la que aprueba la versión 5.0.0 del PLE—, que son los medios de pago del
  artículo 5 de la Ley 28194, la de bancarización.

  Hasta hoy el motor **escribía un medio de pago que nadie sabía leer**: `contasis.medio_pago` vale `001` de fábrica
  y sale en la columna AN de su registro de ventas, sin que existiera en ninguna parte un mapa que dijera qué es
  `001`. Y el catálogo se gana su sitio con un caso concreto: la primera lista que llegó traía tres filas y decía
  que `005` era «tarjeta de crédito» —en el anexo `005` es **tarjeta de débito** y la de crédito emitida en el país
  es `006`—. Un valor publicado no se cambia de significado después, así que los 22 quedan congelados en
  `tests/test_catalogos.py`, con un test que solo comprueba esas dos tarjetas.

### Cambiado

- **Un catálogo se nombra por lo que ES, nunca por su número de tabla** (John, 25-sep-2026). Cada anexo de SUNAT
  numera las suyas empezando por 1, así que al entrar los medios de pago pasó a haber **dos «Tabla 1»** en el mismo
  archivo, a seis líneas de distancia: la de documentos de identidad (Anexo 1 de la RS 112-2021) y la de medios de
  pago (Anexo 3 de la RS 169-2015). El número suelto no identifica nada —y además puede cambiar con la siguiente
  resolución, mientras que lo que el catálogo es, no—.

  Así que los comentarios y las descripciones dicen «tipo de documento de identidad» y «tipo de medio de pago», y el
  número se queda **solo dentro de la `fuente`**, que es la cita de la norma y donde hace falta para encontrarla, con
  su asunto siempre al lado. Toca `catalogos.py`, `modelo.py`, `asiento/indice.py` y el esquema de la respuesta.

## [3.2.0] — 2026-09-25

**La detracción tiene dos tiempos y ahora se sabe en cuál está cada una.** La 2.6 hizo que la constancia del depósito
llegara al archivo; lo que faltaba era poder separar lo pagado de lo pendiente sin copiar la regla en cada aplicación
—y que el vóucher llegara **también a CONCAR**, el único de los cuatro destinos que se quedaba con el comodín aunque
alguien lo hubiera pegado—.

### Añadido

- **`detracciones.estado_de(comprobante, config)`: en qué tiempo está esa detracción**, con `esta_pendiente` al lado
  y los dos estados nombrados (`PROVISIONADO`, `PAGADO`) para que nadie escriba la cadena a mano. Un test los ancla
  al `enum` del esquema del estándar: dos listas que dicen lo mismo en dos sitios acaban diciendo cosas distintas.
- **`diagnosticar` dice las DOS caras: `detracciones_pendientes` y `detracciones_pagadas`**, y las dos con la
  **misma forma** —`serie_numero`, `codigo`, `monto`, `nro_constancia`, `fecha_constancia`—, así que quien pinta las
  dos listas no aprende dos formas. Hasta ahora solo salían las pendientes: una aplicación que quisiera enseñar
  «7 pendientes · 12 depositadas» tenía que deducir las pagadas por su cuenta, con la regla copiada. Y en una
  pendiente que ya trae número se ve de un golpe que lo que falta es la fecha.
- **`detracciones.numero_pendiente(config)`: el comodín, en un solo sitio.** Se preguntaba en el asiento
  (`_numero_pendiente`) y hacía falta también fuera de él, porque el estado no arma ningún asiento.
- **`contaperu diagnosticar` lista además las depositadas**, con su número y su fecha, y marca la pendiente que ya
  tiene número con «falta la fecha del depósito».
- **Los nueve importes que forman el total, descritos en el esquema del estándar.** `exonerado` e `inafecto`
  estaban uno al lado del otro sin una línea que los separara, y la diferencia tiene consecuencia tributaria: lo
  **exonerado** está dentro del campo de aplicación del IGV y una norma lo libera (Apéndices I y II); lo
  **inafecto** queda fuera de ese campo (art. 2 de la Ley), así que nunca hubo impuesto que cobrar — y es lo que
  suele llevar la parte no gravada de un recibo de servicios públicos. Un ERP que integre el estándar tenía que
  adivinarlo. Con ellos van `exportacion`, `isc`, `base_ivap`, `ivap`, `icbper`, `otros` y `total`, que estaban
  igual: describir la mitad de un bloque es peor que no describir ninguno.

  Solo son anotaciones, así que **no cambia ninguna validación** ni la versión del estándar. Quedan 15 campos del
  comprobante sin describir, la mayoría evidentes por su nombre.
- **`INTEGRAR.md`: «Tu propio MCP con el del motor debajo».** Faltaba decir dónde va la capa de agente de un ERP
  —configurar, reportes, análisis, cargar una factura— y la respuesta cabe en una pregunta: **¿necesita TUS datos?**
  Lo que no los necesita ya es del motor; lo que sí, es del ERP, y juntarlas obligaría al motor a tener estado.
  Con las dos formas de combinarlas, un ejemplo que la batería ejecuta, y el aviso de traerse `INSTRUCCIONES`
  aunque no se traiga nada más: es lo que evita que un modelo se invente detracciones.

### Corregido

- **El vóucher del depósito no llegaba a CONCAR**, que es el destino en producción. El número de la constancia
  viajaba dentro de la línea de detracción y la proyección de CONCAR no lo mira: la columna donde va es la **S**, el
  número del documento `DR` —ese documento **es** la constancia, y el comodín solo ocupa su sitio mientras no la
  haya—, y ahí se escribía el comodín siempre. STARSOFT (campo 25) y CONTASIS (columna U) sí lo escribían desde la
  2.6, y `docs/concar/LEEME.md` de la aplicación ya prometía lo que el motor no hacía: «comodín **mientras nadie
  haya pegado la constancia** del depósito». La **fecha** del documento `DR` sigue siendo la de la factura: ningún
  Excel validado dice que sea la del depósito, y eso no se decide de memoria.

### Cambiado

- ⚠️ **Cuándo una detracción cuenta como PAGADA** (criterio de John, 25-sep-2026): hacen falta **las dos cosas**, un
  `nro_constancia` que no sea el comodín **y** una `fecha_constancia`. Antes bastaba el número —y contaba el `estado`
  que trajera el documento—, así que un mes con vóuchers pegados sin fecha salía de la lista de pendientes y nadie
  volvía a mirarlo. Ahora sigue pendiente, y por eso vuelve. Se descartan los **dos** comodines, el configurado y el
  de fábrica: un contribuyente que puso el suyo puede tener guardado el otro de una exportación anterior.
- ⚠️ **El `estado` del documento no se lee: se deduce.** Es un campo informativo —está para que se vea en una
  pantalla o en un informe— y quien lo recibe no puede comprobarlo, así que un `estado` que diga `PAGADO` sin
  constancia no convierte en pagada una detracción que no lo está. Queda escrito en el esquema del estándar, en su
  LEEME y en la hoja de ruta, donde el hito D1 pasa a ser lo que de verdad falta: **casar el archivo del Banco de la
  Nación** con cada comprobante, no escribir un estado.
- **`INTEGRAR.md` dice primero que casi nadie necesita un driver.** La guía dedicaba una sección entera a
  escribir uno y una sola línea a pedir el asiento con `asiento_neutral`, así que un sistema moderno que la leyera
  daba por hecho que le tocaba escribir código aquí. Ahora abre con los tres niveles —leer el documento, pedirle
  el asiento al motor, o escribir tu formato— y solo el tercero pide driver. **Un estándar escala cuando la
  mayoría de los que lo adoptan no escriben código en él**, y un driver que no hacía falta es un traductor más
  que mantener. Se dice también que el canal describe el FORMATO y no la edad del software.

### Cómo migrar

La API pública no cambia y **ningún archivo se mueve** mientras nadie haya pegado una constancia: los 52 casos de
CONCAR, los 44 de CONTASIS y la caracterización de los seis destinos salen idénticos, porque un comprobante sin
vóucher sigue llevando el comodín. Lo que cambia es de quien SÍ lo pegó: su Excel de CONCAR lleva ahora el número
de verdad en la columna S, y si le falta la fecha del depósito su mes vuelve a contarlo como pendiente. Quien lea
`detracciones_pendientes` recibe dos claves más por entrada (`nro_constancia`, `fecha_constancia`) y una lista nueva
al lado; el esquema del diagnóstico las declara.

## [3.1.0] — 2026-09-23

### Añadido

- **`contaperu verificar-documento mi-documento.json`** (y `api.verificar_documento`): un documento contra el
  ESTÁNDAR, su esquema y sus catálogos, sin armar ni exportar nada. Es el espejo de `verificar-driver` —aquel
  comprueba lo que alguien escribe contra el contrato del motor; este, lo que alguien produce contra el contrato
  del estándar— y **hasta ahora no existía ninguno**: quien construía sobre `open-accounting` tenía el esquema
  publicado y ninguna forma de correrlo que no fuera clonar el repositorio y lanzar pytest.

  Separa **errores** de **avisos**, y la distinción es la del propio estándar: un error es no cumplir el esquema,
  y ahí no hay nada que interpretar; un aviso es lo que el esquema no puede decir porque vive en los catálogos —un
  `rol` desconocido se degrada y no rompe la línea, un `tipo` de libro desconocido sí rompe—.
- **`INTEGRAR.md` gana la sección «Si NO usas el motor: construir sobre el estándar».** La guía entera suponía que
  llamas a `contaperu` por una de sus cuatro puertas; esta es para quien no lo hace. Dice qué lleva el documento,
  qué garantiza —las cuentas decididas, el asiento cuadrado, el orden estable—, cómo se enlaza con el origen por
  `id_externo` y por la huella de `_exportacion.comprobantes`, y qué no lleva y por qué.


- **Los casos de conformidad viajan en la rueda** (`contaperu/estandar/conformidad/`). El LEEME del estándar los
  ofrecía para «comprobar que lo que tu sistema produce es correcto, sin escribirle a nadie» y **solo estaban en el
  repositorio**: quien instalaba `contaperu` no los tenía y la única forma de correrlos era clonar. Y un guardián
  nuevo comprueba que **todo** JSON de `estandar/` viaje, que era una regla escrita en `_datos.del_estandar` sin
  nadie detrás — así es como estos llevaban desde que existen sin viajar.
- **Un test de la ruta que `esquema.json` declara** (`"esquema": "../open-accounting.schema.json"`), que el runner
  ignoraba: usaba la copia empaquetada. Son el mismo archivo, pero nada lo comprobaba, y un tercero que respetara
  la ruta declarada podía acabar validando contra otro esquema sin que saltara nada.

### Cambiado

- **El comodín del número de la detracción pendiente se configura** (`detraccion_numero_pendiente`), que era una
  deuda anotada en el código: el TIPO de ese documento se configuraba y el NÚMERO no, «una asimetría de cuando el
  comodín era un detalle de CONCAR». Va en la configuración **general** y no en la del asiento, aunque su hermano
  el tipo sí sea del asiento: el tipo solo existe en la línea comodín `DR`, y este número sale además en las
  columnas de constancia de un registro —las U y V de CONTASIS—, que no arma ningún asiento. Declararlo en la
  sección del asiento habría dejado a CONTASIS sin poder leerlo, y lo cazó el espía del contrato al intentarlo.
- **`contrato.columnas_elegidas(modulo, config, dato)`**: en qué columnas sale un dato, resuelto una sola vez.
  CONTASIS lo reimplementaba contra su propio `por_defecto` y `centro_en_anexo` lo tenía escrito aparte.

### Añadido

- **Un test que corre juntas las cuatro respuestas a «cuál es la tasa del IGV»** sobre el mismo comprobante. Son
  cuatro y las cuatro están bien —el núcleo escribe el cociente, CONCAR lo redondea a entero, CONTASIS declara la
  tasa legal que cuadra y STARSOFT reformatea la de la línea—, pero no había sitio donde se vieran juntas, y el
  snapshot de CONTASIS usa casos donde coinciden: no distinguiría si alguien cambiara una función por otra.
- **Un test de que `CUENTAS_POR_DEFECTO` se lee por su accesor y no en crudo.** Desde la 3.0 guarda dos cosas
  —las contrapartidas, que imputan, y `compras`/`ventas`, que siembran el plan—, y en crudo salen mezcladas.


- **El LEEME del estándar dice de cada juego de conformidad quién puede correrlo.** Los de `esquema.json` los corre
  cualquiera, con un validador y sin el motor. Los de `diagnosticar.json` **no son portables** —nombran drivers del
  motor y esperan la forma de `api.diagnosticar`, que es superficie del paquete y no del estándar— y comprueban que
  ESTE motor decide bien, no el tuyo. Ofrecer los dos como lo mismo prometía de más.

- **El archivo del driver `asiento_neutral` lleva `_exportacion` en su raíz**: la huella del asiento y, por
  comprobante, su identidad y el tramo de líneas que le toca. Hasta ahora eso solo existía en la respuesta del
  API, así que **quien recibiera el JSON a secas se quedaba sin la clave con la que no repetir un comprobante** —
  que es justo lo que `INTEGRAR.md` le pide a un ERP—. El driver tenía el índice en la mano y lo descartaba.

  **No hace falta enmendar el estándar**: su raíz ya admite cualquier clave `_` y `estandar/LEEME.md` dice que un
  productor puede llevar ahí `_exportacion`. Los 24 casos de conformidad siguen pasando sin tocarlos.
- **`asiento.exportacion_de(libro, lineas, indice)`**, que es quien lo arma, y `Cabecera.clave`, para que
  `modelo.identidad_de` sirva igual con un comprobante y con la cabecera de su tramo. `pipeline/armado` pasa a
  delegar en ella: una sola implementación para la respuesta del API y para el archivo, y por eso lo que va
  dentro del documento es idéntico a lo que dice el API, no una versión reducida.

## [3.0.0] — 2026-09-23

### Cambiado — **incompatible: es una 3.0**

- **La cuenta de un comprobante es de su imputación, y nada la suple.** `CONFIGURACION_GENERAL` pierde las dos
  cuentas que la suplían —`cuentas.gasto` (vacía de fábrica) y `cuentas.ventas` (`701101`)— y `asiento.partes_de` se
  queda sin respaldo: lo que nadie imputó se cuenta como `sin_cuenta` y `exigir_requisitos` detiene la exportación.

  Hasta aquí una cuenta por defecto hacía que el motor **dejara de contar** como `sin_cuenta` los comprobantes a los
  que nadie les había puesto una: salían imputados a ella y el mes se daba por listo para exportar. En ventas pasaba
  siempre, porque la de fábrica era real. Es la decisión de John (23-sep-2026) tras verlo en producción: cada
  comprobante tiene su cuenta y un comodín la esconde.

  **Qué hacer al subir:** lo que estaba en `cuentas.gasto` o `cuentas.ventas` pasa a la imputación de cada
  comprobante, por `id_externo` —el argumento `imputacion` o el bloque `imputaciones` del documento—. Una
  configuración que todavía las traiga se rechaza con `ConfiguracionInvalida`, que es lo contrario de perderlas en
  silencio.

- **`CUENTAS_POR_DEFECTO` de un driver tiene dos oficios, y lo dice la clave.** Las de la contrapartida —`cxp`,
  `cxp_detraccion`, `honorarios`, `retencion_4ta`, `igv`, `clientes`— siguen siendo configuración. Las dos nuevas,
  **`compras` y `ventas`** (`contrato.CLAVES_DEL_PLAN`), no: son la cuenta con la que ese sistema registra
  habitualmente una compra y una venta, y **siembran el plan de cuentas** de la empresa que lo abre, para que las
  elija comprobante a comprobante. No imputan solas. Se leen con `contrato.plan_base(driver)`, y
  `contrato.cuentas_por_defecto(driver)` ya no las devuelve.

- **Los tres drivers legacy declaran su bloque entero.** CONCAR era la última excepción —declaraba una sola cuenta
  «porque lo general ya era lo suyo»— y se retiró: un driver se lee de un vistazo y no obliga a ir a buscar qué
  hereda. Sus planes: CONCAR y CONTASIS `631101`/`701101` (PCGE a seis dígitos; la de compras de CONTASIS va marcada
  `# prevista`, porque no consta en ningún manual), STARSOFT `60110100`/`70410001`, las dos de su manual y de una
  instalación real.

### Corregido

- **Un caso de conformidad comprobaba `pedir_a` contra la constante del propio motor**, no contra la respuesta
  del diagnóstico que dice estar verificando (`tests/test_conformidad.py`). Si `diagnosticar` dejara de poner
  `pedir_a`, o lo pusiera mal, los tres casos que lo usan seguirían en verde. Ahora se lee de `que_falta`, y al
  mutar la respuesta caen los tres.

### Añadido

- **Test de las tres cifras del IGV** (`TASA_IGV`, `TASAS_IGV_REDUCIDAS`, `TOLERANCIA_IGV`): no las fijaba
  ninguno. Son de las que depende que el IGV cuadre —`validar` decide con ellas `IGV_NO_CUADRA` e `igv.tasa_legal`
  reconoce con ellas la tasa que un registro declara—, así que cambiarlas movía en silencio lo que el motor acepta.
  Se fija además que la tolerancia sea **la misma** en `validar` y en `igv`: si se separaran, un comprobante
  podría declarar 18 % en el registro y ser `IGV_NO_CUADRA` a la vez.
- **Las cuentas de CONTASIS, comparadas con las que el núcleo decidiría.** `docs/contasis/LEEME.md` promete que
  «el driver no decide ninguna cuenta» y esa frase no la afirmaba ningún test. No sustituye al snapshot, que caza
  que una celda cambie: lo que añade es una fuente independiente —el asiento del núcleo para los mismos
  comprobantes—, que cazaría una divergencia que hubiera estado ahí desde el primer día. Es la pareja que CONCAR
  ya tiene con `test_driver_asiento_neutral`.

## [2.7.0] — 2026-09-22

### Añadido

- **Linter (`ruff check .`), en el CI y antes de un PR.** Acotado a propósito a **código muerto y errores**
  —imports y variables que no usa nadie, redefiniciones, nombres sin definir—, **nunca a estilo**: aquí los
  comentarios se escriben en prosa y 442 líneas pasan de 120 caracteres. Había cuatro `# noqa` en el
  repositorio silenciando a un guardián que no estaba instalado.
- `formatear_fecha` reconoce el **ISO** (`AAAA-MM-DD`), que es lo que el CSV declaraba en sus `Opciones` y lo
  que la línea neutral lleva. Antes ese valor levantaba `ValueError`: no se notaba porque el CSV no pasa por
  ahí, pero su docstring lo ofrece como plantilla para un driver de terceros, que sí lo habría hecho.
- `tests/test_kit_texto.py`: el formateo compartido del kit, probado por sí mismo. No tenía ni un test directo.
- Un guardián de que **todo driver de serie esté en `__all__`**: `starsoft` y `asiento_neutral` llevaban
  tiempo fuera de la lista pública del registro, y no lo cazaba nada porque importarlos seguía funcionando.

- **CONTASIS declara sus `CUENTAS_POR_DEFECTO`** (John, 22-sep-2026), con la misma forma que las de STARSOFT.
  Hoy coinciden una a una con las de fábrica —usa el PCGE a seis dígitos, como CONCAR—, y se declaran igualmente
  para que el día que alguien traiga el plan real de una instalación tenga dónde escribirlo cuenta por cuenta, en
  vez de descubrir que hereda las de otro sistema. Repetir un dato exige un vigilante: `test_cuentas_del_sistema`
  compara el bloque con lo general y se pone rojo si se separan sin que nadie lo decida. **`gasto` no se declara**,
  como en STARSOFT: poner una cuenta real imputaría en silencio toda compra a la que nadie le puso ninguna.
- **Seis reglas nuevas en el examen de los drivers** (`test_contrato_drivers.py`), contra la clase de fallo que
  costó siete versiones al entrar STARSOFT: nadie escribe un importe ni una fecha a mano teniendo el kit, ningún
  corte de texto lleva el número escrito en la proyección —el largo vive junto a su columna—, el nombre del
  archivo sale del kit, y todo driver `legacy` declara con qué cuentas nace. Lo que hoy no las cumple está en
  `TOLERADAS`, con su motivo escrito y un test que avisa cuando una excepción deja de hacer falta.
- **`concar.datos.LARGOS_DE_GLOSA`**: los dos cortes de CONCAR (40 y 30) estaban escritos dentro de la
  proyección, donde no se ven al mirar el formato. Ahora están donde ya los llevan CONTASIS y STARSOFT.
- **`contrato.excluye_tipos(modulo)`**, el accesor que le faltaba a `EXCLUYE_TIPOS`. Era lo único del contrato que
  se leía con un `getattr` crudo desde fuera, mientras `exige`, `no_caben` y `canal` ya tenían el suyo.

### Cambiado

- **`asiento.constancia_de(comprobante)`: la constancia de la detracción, una sola regla.** Estaba escrita dos
  veces, comodín incluido, y el propio docstring de CONTASIS lo admitía: es un driver de REGISTRO, no ve la línea
  de detracción donde el núcleo la deja resuelta, así que la reescribía. Ahora los dos caminos preguntan lo mismo,
  y hay un test que comprueba que responden lo mismo — que es para lo que se extrajo.
- **`kit.forma`**: lo que todo driver `desde_lineas` comprueba y recorre antes de escribir. Las dos guardas
  estaban en CONCAR y en STARSOFT carácter a carácter salvo el nombre del sistema.
- **Los rangos de sub-diario de CONCAR se quedan donde están, y se escribe por qué.** Se miró si sobraban: no
  sobran. Los del núcleo llevan tres cifras y CONCAR añade la etiqueta, los dos códigos `MMNNNN` y el desborde,
  que es lo que un ERP guarda para proponer el correlativo del mes siguiente. Y manda el del driver, porque
  `pipeline/armado.py` funde su resumen al final.


- **Un formateador por cosa, y ningún archivo cambia.** `kit.formatear_monto` acepta ahora lo que trae una línea
  —texto, `Decimal` o nada— y decide el cero por `opciones.cero`, así que el `con_dos_decimales` de STARSOFT pasa
  a ser una llamada a él con las opciones de STARSOFT. `kit.formatear_fecha` acepta el texto ISO además del
  `date`, y con eso desaparece el `formatear_fecha(celdas.fecha(...))` de STARSOFT: dos pasos para decir una
  cosa. `OpcionesArchivo` declara su `cero`, como `Opciones`.
- **Dos conversores de celda salen del driver al kit**: `celdas.importe_exacto` (vivía escondido en CONCAR con
  guion bajo) y `celdas.importe_o_vacia`, que es la regla «un cero deja la celda vacía» que CONTASIS llevaba
  escrita dentro de una expresión. Se documenta que `importe_exacto` **no** es `texto_exacto`: en dinero los
  decimales son parte del dato y `4` no es `4.00`; en un tipo de cambio los ceros de más son ruido.
- **`starsoft.destino_de` NO se unifica con `igv.por_destino`**, y queda escrito por qué: las dos leen
  `destino_igv`, pero aquella reparte base e IGV en tres parejas de importes y esta devuelve un código de la
  tabla de STARSOFT con dos valores que en el estándar no existen.
- `TOLERADAS` del examen de drivers queda **vacía**: nació con dos excepciones y las dos se fueron el mismo día.


- **CONCAR declara `no_caben`, y deja de cortar la serie-número en silencio.** Cortaba a 20 caracteres desde el
  refactor de la 0.7, que es justo lo que la doctrina escrita en CONTASIS prohíbe: un código cortado es otro
  código, y el asiento entraría con un documento que no existe. Los largos que consta que aplica van declarados
  en `datos.LARGOS_DE_CODIGO`; las dos glosas se siguen cortando, porque son texto libre.

  **Con datos peruanos válidos esto no puede dispararse** —serie de 4 más número de hasta 8—, así que no cambia
  ningún archivo. Lo único que se mueve es la respuesta de `diagnosticar/concar`, que **gana la clave `no_cabe`
  vacía**: aparece cuando el driver declara la función, así que ahora los tres legacy responden a la misma
  pregunta. Tres líneas en los fixtures de caracterización, una por documento.

### Corregido

- **Tres variables muertas en `asiento/motor.py`** —`es_usd`, `serie` y `numero`—, del refactor de la 0.7.
  Se calculaban en cada comprobante y se tiraban. No cambian ninguna salida: eran cálculos puros.
- **`COLUMNA_A_CAMPO` de CONCAR**, una tabla de quince líneas que no leía nadie. Lo que documentaba está
  mejor dicho en `datos.CABECERAS`, con los títulos literales de la plantilla oficial y sus notas.
- Veintidós imports muertos, entre ellos el `glosa_de` que CONCAR arrastraba «por compatibilidad con la
  0.10» — compatibilidad que la 2.0 retiró.
- **El bloque `detraccion` de `kit/columnas.py` no declaraba `nro_constancia` ni `fecha_constancia`**, que la
  2.6.0 sí escribe en la línea: un driver de terceros que declarara esa columna lo rechazaba el contrato.
- `starsoft` entra en el guardián de OpenConta (`test_openconta.py`), del que se había quedado fuera: era el
  único driver de serie que no validaba sus respuestas reales contra el contrato HTTP.
- `ARQUITECTURA.md`: la sección de STARSOFT decía que escribía un **Excel** levantado de **dos vídeos**, con el
  número **con ceros** y cinco siglas sin constar. Desde la 2.3-2.5.1 es un TXT en ZIP recalcado de su
  documentación oficial, el número va sin ceros y las siglas sin constar son dos. Y se escribe de una vez
  **dónde vive el asiento estándar**, que se confundía con el driver `asiento_neutral`.

## [2.6.1] — 2026-09-22

### Corregido

- **La glosa larga de STARSOFT se CORTA en vez de detener la exportación.** Era su único `no_caben`, y con
  cuatro comprobantes de más de 60 caracteres el mes entero se quedaba sin archivo. La glosa es **texto libre**:
  cortada sigue diciendo lo que decía. Lo que no se corta es un **código** —una cuenta o una serie cortadas
  serían otra cuenta y otra serie—, y ese criterio ya estaba escrito en CONTASIS; STARSOFT era el único driver
  que no lo seguía, mientras CONCAR cortaba a 40 y 30 y CONTASIS a los largos de sus columnas.

  `no_caben` **se queda declarada y devuelve vacío**: es el sitio donde entrará el día que aparezca un límite de
  verdad, de los que hacen que el sistema rechace la fila.

### Cómo migrar

Nada que tocar. Un mes con glosas largas que antes no se podía exportar, ahora sale, con esas glosas recortadas
al largo de la plantilla.

## [2.6.0] — 2026-09-22

**La detracción tiene dos tiempos y ahora el segundo llega al archivo.** Se provisiona al registrar el comprobante y
se deposita días después —«casi pasando el otro mes»—; hasta hoy esa constancia no volvía a ninguna parte.

### Añadido

- **La línea de detracción transporta `nro_constancia` y `fecha_constancia`** (`asiento.motor._detraccion`), que ya
  estaban declarados en el estándar (`detraccion` del comprobante) y no los usaba nadie. El número cae al
  **comodín** cuando no hay constancia, que es el caso normal al cerrar el mes; la fecha no tiene comodín, porque
  una fecha inventada es peor que ninguna. Se resuelve en el núcleo y no en cada driver: es la contabilidad la que
  dice «esto está pendiente», el driver solo elige en qué columna lo escribe.
- **STARSOFT escribe sus campos 25 y 26**, que estaban declarados y se rellenaban con `""` literal. Van solo en la
  fila del proveedor, como el código y la tasa.
- **CONTASIS escribe sus columnas U y V** —«Constancia de depósito de detracción: número» y «: fecha»—, que
  estaban declaradas con su largo y se escribían vacías. **Revierte la decisión del 12-sep-2026** («no pongas
  nada»), a petición de John del 22: la constancia sale en cualquier destino que tenga el campo.
- El esquema del estándar declara las dos claves nuevas en el bloque `detraccion` de la **línea**, que era
  `additionalProperties: false`.

### Cambiado

- ⚠️ **El comodín pasa de `9999999999` a `999999999`** — de diez nueves a **nueve**, contados por John. **Esto
  mueve el asiento de CONCAR**, no solo el de STARSOFT: es el número del documento comodín de la línea `DR`, y así
  se ha importado ya en un CONCAR real. Los asientos con detracción que se exporten a partir de ahora llevan un
  dígito menos que los que ya están importados.
- La **huella del asiento** de un comprobante con detracción cambia, por lo anterior y porque su línea lleva ahora
  la constancia. Las de soles sin detracción y las de dólares no se mueven.

### Cómo migrar

La API pública no cambia. Lo que cambia es **el archivo** de tres destinos, y el comodín en todos ellos. Quien
guarde `nro_constancia` en el bloque `detraccion` de un comprobante lo verá salir; quien no, verá el comodín donde
antes había un hueco.

## [2.5.1] — 2026-09-22

### Corregido

- **El número del documento de STARSOFT va SIN ceros a la izquierda** (John, 22-sep-2026, viéndolo dentro de su
  sistema): en la columna Documento de su asiento salía `E00100000105` y lo quiere `E001105`. Afecta a las dos
  columnas que dicen el documento —`NRO DOCUMENTO` y la `GLOSA`—, porque no puede escribirse de dos formas en la
  misma fila. **La serie se sigue rellenando a cuatro**, y no es lo mismo: ahí el hueco marca dónde empieza el
  número, como pide el manual («si es de 3, un espacio en blanco y el numero desde la quinta»).

  Hasta ahora se rellenaba a ocho, leído de una captura de la hoja `PLANTILLA`; eso era cómo guarda los números
  **esa** instalación, no lo que el formato exige. Con esto STARSOFT deja de ser la excepción: el SIRE, CONCAR y
  CONTASIS ya escribían el número así, y era la regla de la casa desde antes. Se reutiliza
  `modelo.numero_sin_ceros`, que ya existía.

### Cómo migrar

Nada que tocar. Cambia **el archivo de STARSOFT** en dos columnas, en la dirección que pidió quien lo importa.

## [2.5.0] — 2026-09-22

**Las cuentas dejan de ser unas para todos, y el archivo de STARSOFT se recalca de sus ejemplos oficiales.** Dos
trabajos que empezaron por sitios distintos y acabaron en el mismo: lo que el motor daba por universal era, en
realidad, lo que hace CONCAR.

### Añadido

- **Un driver puede declarar con qué cuentas nace una empresa que lleva su sistema** (`CUENTAS_POR_DEFECTO`). Las
  cuentas se apilan en tres capas: las de fábrica, encima las del sistema al que se exporta y encima las que la
  empresa guardó. Se declaran **solo las que cambian**, así que lo que un driver no diga lo sigue heredando de lo
  general, hoy y el día que lo general mejore. El contrato las valida contra el bloque `cuentas` de lo general.
- `configuracion_por_defecto` acepta un `driver` y devuelve entonces lo general con las cuentas de ese sistema y
  solo su sección, igual que `describir_configuracion`. Es con lo que una aplicación siembra una empresa que ya
  dijo con qué sistema trabaja: sembrar la de todos le daba a un contribuyente de STARSOFT las cuentas de CONCAR.
  El parámetro es opcional y quien llamaba sin él sigue llamando igual.
- **STARSOFT declara las suyas, de ocho dígitos.** Cuatro constan en el manual —facturas por pagar `42120001`,
  IGV `40111000`, clientes `12120001`, ingresos `70410001`— y siete valores se deducen de su patrón (la subcuenta
  del PCGE de cuatro dígitos más un correlativo de cuatro; las de raíz de cinco completan con tres), marcados uno
  a uno como defecto configurable. `gasto` NO se declara: en lo general va vacía a propósito y la del manual
  (`62010001`) es una cuenta de gasto real, que de respaldo imputaría en silencio toda compra sin cuenta.
- **CONCAR declara su cuenta de gasto** (`631101`). Es la única en la que se aparta, porque las demás cuentas de
  lo general ya son las suyas — el PCGE a seis dígitos salió de ahí y hasta hoy no estaba dicho en ninguna parte.

### Corregido

- ⚠️ **Las cuentas 62 llevan centro de costo** (`cuentas_con_centro` pasa de `["63", "65", "70"]` a
  `["62", "63", "65", "70"]`), **para cualquier sistema**. La regla se escribió de una frase que no decía nada del
  62 y nadie lo echó de menos. **Tiene dos caras:** una 62 pasa a escribir su centro y pasa a exigirlo, así que un
  mes con cuentas 62 y sin centro deja de estar «listo para exportar». Quien tenga la lista guardada no lo recibe.
- ⚠️ **En STARSOFT la detracción no es un asiento: son campos de la fila del proveedor.** Su tabla le dedica seis
  —24 afecto, 25 número, 26 fecha, 31 código, 34 tasa, 35 importe— y sus ejemplos llevan tres filas por
  comprobante. Hasta ahora se escribían cinco, porque el driver proyectaba tal cual lo que el núcleo le daba: en
  CONCAR el traslado a la cuenta de detracciones son dos líneas más. **Una compra con detracción sale ahora con
  las mismas tres filas que una sin ella**, y el archivo cuadra igual. El asiento del motor no cambia.
- ⚠️ **La nota de débito de STARSOFT es `CD` y no `ND`**, heredada de CONCAR y marcada «por confirmar». Es el
  mismo error que `NC` en vez de `CC`: el archivo entra igual y el sistema clasifica el comprobante como otra
  cosa. Los mismos ejemplos confirman `TK` y `RC`; de las cinco siglas sin constar quedan dos.
- **El orden de las filas de STARSOFT es el de sus ejemplos**: una compra va IGV, proveedor, gasto; una venta,
  cliente, IGV, ingreso. Se ordena en el driver y no en el núcleo, porque el orden entra en la huella del asiento.
  El caso que lo destapó es la nota de crédito de ventas, que al invertirse los sentidos salía al revés.
- **La columna `GLOSA` de STARSOFT vuelve a llevar el documento** (`FT E001-00000871 /`), con el concepto en
  `GLOSA MOVIMIENTO`: es lo que hacen sus treinta ejemplos, y revierte la decisión del 21-sep-2026.
- **La tasa del IGV sale `18.00`** y no `18`, y los importes que no aplican van `0.00` y no vacíos en compras
  (porcentaje de operaciones mixtas, valor CIF, tasa e importe de detracción). En ventas no: los suyos van en
  blanco.

### Cómo migrar

Quien integre el motor no tiene nada que tocar: la API pública no cambia y el parámetro nuevo es opcional. Lo que
cambia es **el archivo de STARSOFT**, en la dirección correcta, y **qué cuentas exigen centro de costo**, que
afecta a todos los destinos. Si una empresa ya tenía `cuentas_con_centro` guardada, no se mueve. Si prefieres que
el motor siga avisando de las compras sin cuenta hacia CONCAR, deja `cuentas.gasto` en blanco en su configuración:
lo guardado manda sobre lo que traiga el driver.

## [2.4.0] — 2026-09-22

**Las huellas NO cambian.** Esto toca la proyección de STARSOFT a columnas, no el asiento: ni un fixture de
snapshot ni el de líneas neutrales se movió.

**STARSOFT se recalca de su documentación oficial.** Hasta hoy el driver se levantó de dos vídeos y de cuatro
capturas de la hoja `PLANTILLA` de Excel. John consiguió la documentación de STARSOFT —«Sistema de Contabilidad ·
Documentación», compras y ventas, con la tabla de campos y **ejemplos de TXT sacados del propio sistema**— y la
importó de verdad: el archivo entró, y al compararlo con los ejemplos aparecieron dos errores que la hoja de
Excel escondía. Lo que dice el manual está volcado en `STARSOFT-INTEGRACION.md`, campo a campo; los PDF no
entran al repositorio, que es público y son de otra empresa.

### Corregido

- ⚠️ **La línea llevaba campos de más: 38 en compras y 34 en ventas, cuando son 35 y 27.** La regla que la
  plantilla de Excel escondía es que **el número del ítem en el manual no es su posición en la línea**: varias
  columnas dependen de un «concepto general» de cada instalación y, dice literal, «si el concepto está en falso,
  **no incluir la columna**» — así que no ocupan sitio. La hoja las tiene todas; el archivo, no. Quedan
  declaradas en `datos.CONDICIONALES`, con el concepto del que depende cada una, para que conste que existen y
  por qué no se escriben. En compras salían de más `NRO FILE`, `OTROS TRIBUTOS` e `IMP BOLSA`; en ventas esas
  tres y además `NUM DOC FINAL`, `VALOR ISC`, `OTROS TRIB` y `EXONERADO`.
- ⚠️ **Las dos fechas estaban cruzadas, y solo se notaba con un comprobante extemporáneo.** El manual pide que
  la del DOCUMENTO sea la emisión y que la de REGISTRO caiga dentro del periodo; el driver escribía la del
  asiento en la primera y la emisión en la segunda. Con una factura de julio anotada en agosto rompía las dos
  reglas a la vez: la del documento salía **mayor** que la de registro, y la de registro **no era del periodo**.
  Dentro de su propio mes las dos coinciden, y por eso ningún ejemplo lo delataba. En ventas van en posiciones
  cambiadas respecto a compras (5 registro, 10 emisión) y también se corrige.
- El centro de costo de ventas se mueve de la columna `AA` a la `X`, que es su posición real ahora.

### Añadido

- Tres pruebas contra el manual: el número de campos de cada libro, las dos fechas con un comprobante
  extemporáneo, y que **el tipo de conversión (`VTA`) va en TODAS las líneas** y no solo en la del tercero —
  los ejemplos oficiales lo traen en las tres y el manual de compras lo da por obligatorio sin distinguir por
  cuenta. Era una duda razonable; sin prueba, volvería.

### Cómo migrar

Nada que tocar en quien integre el motor: la API pública no cambia. Lo que cambia es **el archivo**, y en la
dirección correcta — si alguien guardaba archivos de STARSOFT generados antes, los nuevos tienen menos campos y
las fechas en su sitio. Los tres fixtures de caracterización se regeneraron: su diff es exactamente `|D|||||` →
`|D||` en compras y el recorte equivalente en ventas.

## [2.3.0] — 2026-09-22

**Las huellas NO cambian.** Esto toca cómo se escriben los bytes, no el asiento, y la batería lo confirma sin
regenerar un solo fixture del SIRE ni de los snapshots.

### Cambiado

- **STARSOFT escribe un TXT de palotes envuelto en un ZIP, y ya no un CSV** (John, 22-sep-2026). Es una de las
  dos vías de carga del sistema —la otra es su plantilla de Excel— y el formato sale de un TXT de STARSOFT de
  verdad: campos separados por `|`, **sin fila de cabecera** y sin palote al final. El CSV era provisional,
  para poder revisarlo columna por columna mientras no se conocía la plantilla; ahora se conoce.

  El archivo pasa a `STARSOFT_COMPRAS_202507_20601234567.txt` dentro de su `.zip`, y el formato, de
  `starsoft_csv` a `starsoft_txt`.

- **Las fechas de STARSOFT salen en `DD/MM/AAAA` y no en ISO.** Es un defecto que llevaba ahí desde el primer
  día y que el CSV también tenía: el driver escribía `2025-07-01` donde su hoja y su TXT dicen `01/07/2025`.
  Son **cinco columnas en compras y cuatro en ventas**, y se traducen **por la clase declarada de la columna**,
  así que la columna de fecha que se añada mañana sale bien sin acordarse de nada.

### Añadido

- **Un driver de archivo puede pedir que su salida viaje comprimida**, con `comprimir=True` en sus
  `OpcionesArchivo`. Hasta ahora el ZIP estaba atado a la FORMA del driver: solo lo hacía la rama de texto, que
  es la del SIRE, y un driver de asientos como STARSOFT no podía usarla sin dejar de recibir el asiento y de
  declarar su configuración. Comprimir es del formato, no de la forma.

  Quien comprime sale además como el SIRE en toda la superficie —`texto` legible, `zip_base64` y `archivo_zip`
  en la respuesta, el TXT y el ZIP en disco desde la CLI, los dos adjuntos en el MCP— **sin que nada de eso
  cambiara**, y conservando lo que la rama de texto no da: el resumen con el cuadre y la huella.

- **`OpcionesArchivo` gana `fecha`**, con los mismos valores que `Opciones`. Vacío —el defecto— deja las fechas
  como vienen, en ISO, que es lo que quiere un formato de intercambio como el CSV o el asiento neutral.

### Documentación

- **Este driver es el de STARSOFT *Desktop*, y ahora lo dice.** Existe además **STARSOFT Web (Gold Edition)**,
  con API pública, que será `starsoft_web` — el hito A5 de la hoja de ruta, **abierto a quien quiera
  escribirlo**. Lo que este driver resolvió le sirve casi entero: las siglas, los sub-diarios, el destino del
  IGV, las cuentas y la proyección son los mismos; lo distinto es a dónde van los datos.

## [2.2.0] — 2026-09-21

> ⚠️ **Todas las huellas de asiento cambian.** Es lo primero que hay que mirar al subir: la fórmula es la
> misma, pero el contenido que resume no. Quien guarde huellas para reconocer una tanda ya exportada verá las
> de antes como distintas. **Ni un importe, ni una cuenta, ni un sentido se mueven**, y no es una impresión:
> al regenerar los snapshots congelados se comparó celda a celda contra los anteriores.
>
> Cambian por dos motivos, los dos comprobados:
>
> - **la glosa pierde sus prefijos** — 57 celdas por snapshot, todas glosas y ninguna otra;
> - **el asiento de una venta reordena sus líneas** — 7 de los 52 casos, todos de venta, y en los 7 la lista
>   de *(cuenta, sentido, importe)* es la misma permutada.
>
> Las huellas de los asientos de COMPRA solo cambian por lo primero; su orden no se toca.

### Añadido

- **El canal del SIRE, descrito como datos**: `catalogos_api_sire()`, `GET /v1/catalogos/sire-api` y el recurso
  `contaperu://catalogos/sire-api`, leídos de `datos/sunat/sire_api.json`. Trae los dos caminos de OAuth de SUNAT,
  las rutas **por libro**, los parámetros obligatorios de cada operación, la metadata de TUS, los estados del
  ticket y los códigos de retorno, cada bloque con su fuente y su `actualizado_al`.

  **Esto NO es un cliente y no lo será.** El motor sigue sin salir a la red: `tests/test_frontera.py` prohíbe
  importar `httpx` o `socket` y `conftest.py` mata cualquier conexión. Es la descripción de una API ajena, el
  mismo papel que ya cumplen los formatos de CONCAR, CONTASIS y STARSOFT —describir un sistema ajeno sin hablar
  con él— y lo que el criterio del hito D7 llama separar la normalización del transporte. El transporte, las
  credenciales y el estado se quedan fuera.

  Existe porque el conocimiento del FORMATO ya estaba resuelto una vez para todos y el del CANAL no: cada casa de
  software lo vuelve a reunir a mano desde dos manuales de SUNAT que **se contradicen entre sí** (`codTipoArchivo`
  es `1=csv` en compras y `1=excel` en ventas, y está así en los dos PDF). Incluye lo que más caro cuesta
  descubrir a base de rechazos: que RVIE y RCE no comparten rutas y cruzarlas devuelve **500 de nginx** y no 404;
  que desde la v24 `archivoreporte` exige cuatro parámetros más o responde 500; que el código útil del 422 vive
  dentro de `errors[]` y no en el `cod` de arriba; que el error **1024** significa «ya entró» y no «falló»; y que
  **«Generar el registro» no existe por API** (RS 000040-2022 art. 8.3), así que el techo de cualquier
  integración es dejar el mes en preliminar.

- **`INTEGRAR.md` explica el SIRE de punta a punta**: de dónde salen los bytes y el nombre, que el nombre lo
  impone SUNAT y renombrarlo hace que lo rechace, que ese nombre ES la política de idempotencia, que el ZIP es
  reproducible, que el SIRE no lleva huella, y dónde acaba el motor y empieza tu conector.

### Cambiado

- **La glosa es la misma en todas las líneas del comprobante, sin prefijos.** Las líneas derivadas
  anteponían lo que las identificaba —`IGV - `, `RET 4TA - `, `DETRACCION - `— y era información repetida:
  qué es cada línea lo dicen su `rol` y su cuenta, que es como la buscan los seis drivers. Ninguno leía la
  glosa para decidir nada.

  El prefijo además se comía el dato. CONCAR admite 30 caracteres en su columna de detalle: con un concepto
  real, la línea de la detracción llegaba como `DETRACCION - SERVICIO DE TRANS` —sobrevivía la etiqueta y se
  perdía el concepto—. Ahora llega `SERVICIO DE TRANSPORTE DE MATE`.

  Vale para **todos los drivers y para el asiento neutral**, porque se quita en el motor y no en la salida.
  Enmienda [0013](estandar/enmiendas/0013-glosa-sin-prefijos.md); el esquema no se toca y `open-accounting`
  sigue en **1.0**. Quien busque sus líneas por `rol` no nota nada; quien buscara la del IGV por el texto
  `"IGV - "` deja de encontrarla.

- **El asiento de una VENTA sale `cliente · IGV · ingreso`**, y no `cliente · ingreso · IGV`. Lo piden dos
  archivos reales de STARSOFT —una hoja de su plantilla y un TXT de otro generador— y era la única asimetría
  entre los dos libros: en compras el motor ya ponía el IGV justo detrás del principal. Las cuentas, los
  sentidos y los importes son los mismos, y la partida cuadra igual; **cambian las huellas de los asientos de
  venta**, porque el orden entra en la huella. Las de compras no se mueven.

  Se comprobó caso por caso al regenerar los snapshots: de los 52 congelados cambian 7, **todos de venta y en
  todos solo el orden** —misma cuenta, mismo sentido, mismo importe—.

- **STARSOFT: las dos columnas de glosa dicen lo mismo, el concepto del comprobante** (John, 21-sep-2026). La
  principal llevaba el documento (`FT F001-00000202 /`), que es lo que muestra una de las hojas, pero el tipo y
  el número ya viajan en sus propias columnas: repetirlos gastaba la glosa en decir dos veces lo mismo.

- **El tipo de cambio viaja en la línea del asiento aunque la moneda sea soles.** Es un hecho del comprobante,
  y hasta ahora el núcleo lo descartaba en PEN — lo que dejaba sin él a un destino que lo pide en todas sus
  filas: STARSOFT (John, 21-sep-2026, confirmado por la hoja real, que lo muestra en comprobantes en soles).
  Cuándo se escribe pasa a ser decisión de formato, que es de cada driver: **el Excel de CONCAR no cambia ni una
  celda**, porque sigue llenando su columna `G` y su `H` solo en moneda extranjera, que es como está validado.

  El motor **no inventa un tipo de cambio**: si el comprobante no lo trae, la columna sale vacía. No tiene tabla
  de tipos de cambio ni sale a la red.

- **STARSOFT: la plantilla de COMPRAS se calca del archivo real y pasa de 32 columnas a 38.** Cuatro capturas
  más de la hoja `PLANTILLA` (John, 21-sep-2026). Faltaban las tres columnas de la detracción que van juntas
  —`DETRACCION`, `NRO DOC DETRACCION`, `FECHA DETRACCION`— y `FECHA DOC REF`, así que **desde la `X` todo
  estaba corrido cuatro posiciones**; al final aparecen `OTROS TRIBUTOS` e `IMP BOLSA`. Los nombres pasan a ser
  los de la hoja (`CTA CONTABLE`, `FECHA DOCUMENTO`, `DOCUMENTO ANULADO`, `DEBE / HABER`, `NRO FILE`…).

  La captura **confirma el `04`** del sub-diario de compras, los cuatro dígitos del comprobante, el `03` del
  tipo de anexo y la serie rellenada a cuatro (`020 00044419`). Y cierra una duda: **`IGV POR APLICAR` pasa a
  `0`** —el `1` sería que el IGV está pendiente de aplicación—, porque la hoja la muestra con `0` en todas las
  filas. Estuvo vacía mientras la única fuente fue la narración del vídeo.

- **STARSOFT: la plantilla de VENTAS se calca del archivo real y pasa de 25 columnas a 34.** Cuatro capturas de
  la hoja `PLANTILLA` abierta en Excel con datos dentro (John, 21-sep-2026) corrigieron el mapa entero: faltaban
  `TIPO ANEXO` (`F`) y `CODIGO CLIENTE` (`G`), así que **de la `G` en adelante todo estaba corrido una
  posición**, y aparecen `VALOR ISC`, `OTROS TRIB`, `FECHA DOC REFERENCIA`, `NRO FILE`, `EXONERADO`,
  `OTROS CARGOS` e `IMP BOLSA`. Los nombres pasan a ser los literales de la hoja (`CTA CONTABLE`,
  `DOCUMENTO ANULADO`, `DEBE / HABER`, `CENTRO DE COSTOS`…), que **no son los de compras**: son dos plantillas y
  cada una se calca de su fuente. La de compras sigue levantada del vídeo.

  Con ellas se corrigen tres reglas que el vídeo no dejaba ver: **la serie se rellena a cuatro caracteres** —el
  número ocupa 12 siempre, `F00100000202` y `001 00036207`, así que una boleta salía con 11—; **`RUC CLIENTE` y
  `RAZON SOCIAL` van solo en la fila del cliente**, no repetidos en las tres; y la glosa del documento es
  `BV 001 -00036207 /`.

- **STARSOFT: la columna `D` se llama `COMPROBANTE`** (John, 21-sep-2026), en los dos libros, que es como la
  llama la plantilla real. La función que la calcula sigue llamándose `voucher`, superficie pública congelada.

- **STARSOFT: el tipo de anexo se parte en dos, y los dos traen valor de fábrica.** El maestro de proveedores
  y el de clientes son distintos en STARSOFT, así que `tipo_anexo` —una sola clave, vacía— pasa a
  `tipo_anexo_proveedor` (`03`, compras) y `tipo_anexo_cliente` (`02`, ventas). Antes había que elegir cuál de
  los dos maestros salía bien.

- **STARSOFT: la plantilla de VENTAS gana la columna `TIPO ANEXO` en la `F`**, que este repositorio daba por
  inexistente porque el vídeo no la mostraba. La confirma una captura de la hoja `PLANTILLA` abierta en Excel
  (John, 21-sep-2026), la fuente más fuerte que tiene el driver: no es una narración, es el archivo. Las veinte
  columnas siguientes se corren una letra.

- **El sub-diario de compras de STARSOFT es `04` y no `4`** (John, 21-sep-2026). El vídeo dice «cuatro» y de
  ahí salió un `4` a secas; el formato lleva los dos dígitos, como el `03` de ventas —que sí estaba bien desde el
  principio y venía delatando la inconsistencia—. Es un valor por defecto configurable, así que quien ya lo tenga
  puesto a mano no se entera; quien use el de fábrica verá `04` en la columna y en las claves de
  `resumen["sub_diarios"]`.

- **La columna `ANULADO` de STARSOFT sale `0` y no en blanco**, en compras y en ventas. Un comprobante que está
  entrando al registro no está anulado, y afirmarlo es más claro que callarlo (John, 21-sep-2026). Su hoja admite
  las dos formas —«Blanco o `0` por defecto»— y se elige la que afirma, que además es lo que ya hacían
  `IMPORTACION` y `EXPORTACION` en la misma fila. Con la captura de la hoja real, `IGV POR APLICAR` y
  `DETRACCION` se sumaron al mismo criterio: en una fila de compras las cuatro banderas dicen `0`.

## [2.1.0] — 2026-09-21

**El archivo que produce cada driver cambia de nombre.** Si tienes un script que lo busca por su nombre, es lo
primero que hay que mirar de esta versión.

La regla nueva es **`SISTEMA_LIBRO_PERIODO_RUC`** y vale para los cinco drivers de sistema:

| Antes | Ahora |
|---|---|
| `CONCAR_20601234567_202507_COMPRAS.xlsx` | `CONCAR_COMPRAS_202507_20601234567.xlsx` |
| `CONTASIS_20601234567_202507_COMPRAS.xlsx` | `CONTASIS_COMPRAS_202507_20601234567.xlsx` |
| `STARSOFT_20601234567_202507_COMPRAS.csv` | `STARSOFT_COMPRAS_202507_20601234567.csv` |
| `asiento_20601234567_202507_compra.csv` | `CSV_COMPRAS_202507_20601234567.csv` |
| `asiento_neutral_20601234567_202507_compra.json` | `ASIENTO_NEUTRAL_COMPRAS_202507_20601234567.json` |

El sistema delante y el RUC al final es cómo se busca un archivo cuando se llevan 30-80 contribuyentes: por
sistema y por mes. Hasta aquí convivían tres convenciones —la de los tres ERP, la del CSV en minúscula y con el
libro en singular, y la del SIRE— porque cada driver repetía su propia `f-string`.

**El TXT del SIRE NO cambia** y es la única excepción: su nombre lo impone SUNAT (Tablas 6 y 13), y además
`comparar_sire.registro_de()` lo lee para saber si un archivo es de ventas o de compras. Queda escrito en
`drivers/sire/txt.py`, junto a la función, para que nadie lo unifique «por coherencia».

### Añadido

- **`drivers.kit.nombre_de_archivo(sistema, libro, opciones)`** — la regla, escrita una vez. Un driver de
  terceros la llama y su archivo se llama como los demás sin decidir nada.

### Cambiado

- **El voucher de STARSOFT conserva sus cuatro dígitos: `0001`, no `1`.** El motor numera `070001` (mes +
  correlativo, que es lo que pide CONCAR) y a STARSOFT se le quita el mes; hasta ahora ese recorte pasaba por
  `int()` y se llevaba por delante los ceros, que son el ancho del campo. **CONCAR no cambia**: su columna C
  sigue llevando `070001`, como dice su plantilla. Ojo al revisar el CSV: Excel muestra `0001` como `1` — el
  archivo es correcto, engaña el visor.

### Arreglado

- **STARSOFT devolvía `sub_diarios` como lista** (`["4"]`) en vez del diccionario de rangos que devuelven los
  demás, y como el `resumen` del driver se funde ENCIMA del que calcula el núcleo, borraba `desde`, `hasta`,
  `desde_codigo`, `hasta_codigo` y `desborda`. Eso es justo lo que un ERP guarda para proponer el correlativo del
  mes siguiente: quien lo leyera esperando un diccionario —como hace la aplicación que integra el motor— se
  encontraba una lista. Ahora el driver no pone esa clave y manda la del núcleo.

### Nota para quien integra

Ninguna huella se mueve y la API pública no pierde ni cambia un nombre: el correlativo no entra en la huella y el
voucher se calcula al proyectar, no en la línea neutral. Los archivos ya exportados y guardados conservan el
nombre que tenían — la regla vale para lo que se exporte de aquí en adelante.

## [2.0.0] — 2026-09-21

**Se retira la compatibilidad con la 0.x. Quien integró con la 1.x no tiene que cambiar una línea.**

Esta versión mayor **no cambia la API pública**: `contaperu.api` conserva cada nombre con su firma, y
`tests/test_superficie_publica.py` lo demuestra al seguir pasando contra el mismo
`fixtures/superficie/1.0.json`, sin regenerarlo. Lo que desaparece es la capa que traducía las rutas de la 0.x.

**Por qué ahora, y por qué no rompe a nadie.** El repositorio prometía que lo que una aplicación importaba en la
0.10 seguiría resolviendo hasta la 2.0. Esa promesa **no protegía a un solo usuario**: ninguna versión 0.x llegó a
publicarse en PyPI. La primera publicada es la **1.1.0** (19-sep-2026); las 0.7 a 0.10 y la propia 1.0.0 existen
solo como tags de git, y entre `v0.10.0` y `v1.0.0` pasaron 101 minutos. Nadie pudo instalar nunca una 0.x.

### Retirado

- **Cinco módulos que no contenían nada** —`contaperu.operaciones`, `contaperu.generar`, `contaperu.cli`,
  `contaperu.formato` y `contaperu.servidor_mcp`— y el paquete `_compat/` que los sostenía. Eran tablas de
  redirección: cero `def`, cero `class`. Lo que hacían lo hace `contaperu.api`, y los comandos instalados
  (`contaperu`, `contaperu-mcp`, `contaperu-http`) ya apuntaban a `contaperu.puertas.*` y no cambian. En su lugar,
  `python -m contaperu.puertas.cli`.
- **`drivers.concar.construir`**, la forma de CONCAR hasta la 0.10. El archivo se pide a `api.exportar_archivo`.
- **`comparar_sire.leer(ruta)`**: el núcleo no lee disco. Entra `leer_bytes(datos)`.
- **La tabla del PCGE por ruta de archivo** (`pcge.adaptar(lineas, ruta)`, `pcge.cargar_equivalencias(ruta)`). La
  tabla entra como diccionario; el archivo lo abre quien llama. `adaptar` pierde su segundo parámetro posicional.
- **Los nombres que `asiento.motor` y `drivers.concar.xlsx` reexportaban** de la 0.10 (`Opciones`,
  `formatear_numero`, `numerar`, `huella`…). Viven en `contaperu.drivers.kit` y en su módulo.

### Cambiado

- **`_obsoleto.RETIRO` pasa a `"3.0"`.** El módulo se queda, sin un solo usuario, a propósito: `RutaObsoleta` es
  parte de la API pública —una aplicación la filtra con precisión— y el circuito ya está escrito y probado para la
  próxima vez que algo cambie de sitio. Lo cubre `test_api.py`, sobre un módulo de mentira.
- **La batería baja de 1117 a 1015 tests.** Se van `test_compat_superficie.py` y `test_compat_firmas.py`, que
  congelaban la superficie de la 0.10 y cuyo propio docstring decía que la promesa duraba «hasta la 2.0».
  `test_caracterizacion.py` deja de caracterizar por dos rutas y queda con una: lo que congelan sus JSON **no
  cambió** al retirar la otra.

### Cómo migrar

Desde la 1.x, `pip install -U contaperu` y nada más. Si tu código importa alguno de los nombres retirados —cosa
que solo podría pasar si copiaste código de un tag de git—, la tabla de la 1.0 en este mismo CHANGELOG dice dónde
vive cada uno hoy.

## [1.4.0] — 2026-09-20

**Un driver de asientos ya puede leer los hechos tributarios del comprobante, y hay un driver de STARSOFT.**
Lo segundo destapó lo primero.

### Añadido

- **El driver `starsoft`**, el cuarto de canal `legacy`. STARSOFT importa asientos desde un Excel con una
  plantilla que él publica: cada fila es una cuenta con su debe o haber, y las de un comprobante comparten
  cabecera. Es `desde_lineas`, como CONCAR, y el núcleo sigue poniendo toda la contabilidad.

  Lo que lo separa de CONCAR, con el mismo documento delante: el sub-diario de compras es `4` y el de ventas
  `03`, no `11` y `05`; el voucher va limpio (`1`) y no con el mes delante (`070001`); el número del documento va
  pegado y con ceros (`F13600000431`), al revés que en CONCAR y el SIRE; la nota de crédito se llama **`CC`** y
  no `NC` —`FT` y `BV` sí coinciden, que es lo que hace la trampa peligrosa—; y lleva una columna que CONCAR no
  tiene, **`DESTINO`**, porque su plantilla mezcla el asiento con el registro tributario en la misma fila.

  **Está EN PRUEBAS, y se dice donde se ve.** El formato se levantó de dos vídeos y sus capturas
  (`STARSOFT-INTEGRACION.md`), no de una plantilla oficial: cinco de sus columnas están inferidas de una
  narración y cinco de sus ocho siglas son las de CONCAR como punto de partida, todas marcadas en el código.
  Por eso escribe **un CSV revisable y no el `.xlsx` definitivo**, y su docstring dice «EN PRUEBAS» donde el de
  CONTASIS dice «Aceptado (13-sep-2026)». Nadie ha importado todavía en STARSOFT un archivo que genere.

- **La cabecera del índice lleva ahora todos los hechos del comprobante**: 32 campos donde había 13.

  Un driver de REGISTRO —el SIRE, CONTASIS— recibe el comprobante entero. Uno de ASIENTOS solo ve las líneas y
  la cabecera, y esa cabecera tenía los trece campos que CONCAR necesita. Bastó mientras el único driver de
  asientos escribiera contabilidad pura: de las 41 columnas de CONCAR **ninguna es el destino del IGV**, así que
  el dato podía caerse sin que nadie lo notara. Un comprobante con `destino_igv: "DGNG"` producía exactamente el
  mismo Excel que uno con `DG`.

  Se caían diecinueve campos, y diecisiete son columnas oficiales del registro de compras y ventas de SUNAT.
  Entran todos: `numero_final`, `contraparte_tipo_doc`, los dos descuentos, `exonerado`, `inafecto`,
  `exportacion`, `isc`, `base_ivap`, `ivap`, `icbper`, `otros`, `retencion`, `destino_igv`, `valor_no_gravado`
  —ya resuelto—, `anio_dua`, `cod_dep_aduanera`, `clasif_bienes` e `id_contrato`.

  **Lo que entra de verdad es la regla**, y `tests/test_cabecera.py` la hace cumplir contra el esquema publicado
  y no contra una lista escrita a mano: la cabecera lleva **todo hecho contable o tributario del comprobante y
  ningún dato del proceso que lo produjo**. Un campo nuevo del estándar o entra en la cabecera, o se declara como
  lo que no es un hecho, con su motivo. Fuera quedan siete —`origen`, `confianza`, `archivo_nombre`,
  `datos_originales`, `estado`, `excluida`, `observaciones`—: un driver que mirara `confianza` estaría decidiendo
  contabilidad con la certeza de un modelo de lenguaje.

  **Va a la cabecera y no a la huella, por razones medidas.** La huella del motor responde «¿este asiento ya
  salió?» y va sobre las líneas; si los hechos tributarios entraran, dos exportaciones con el mismo asiento
  darían huellas distintas y el aviso de lote repetido dejaría de dispararse. Hay un test que lo fija. Y cambiar
  la fórmula invalidaría todas las guardadas por quien las persista; añadir a la cabecera no invalida ninguna.

### Cambiado

- **`ARQUITECTURA.md` deja de contradecir a `CONTRIBUTING.md`.** Uno invitaba a escribir un driver «sin esperar a
  nadie» y el otro decía que «hasta entonces no se publica ningún driver ni esqueleto». Un colaborador que
  quisiera hacer el de SISCONT, o mejorar el de CONCAR, leía el segundo y se iba, que es lo contrario de un
  núcleo contable abierto. Lo que esa regla protegía —no prometer que un formato funciona cuando nadie lo ha
  importado— se consigue **declarando el estado, no prohibiendo el código**, que es lo que ya hacía el docstring
  de CONTASIS con su línea de «Aceptado».

  En su lugar queda escrito el criterio: **las mejoras se evalúan y lo que haga falta se cambia**, con el precio
  de cada tipo de cambio en una tabla —añadir es barato, tocar el estándar pide una fuente, cambiar la huella
  invalida las guardadas—. No son prohibiciones: es lo que cuesta, escrito antes de hacerlo.

## [1.3.0] — 2026-09-20

**La puerta MCP deja de decidir por el contribuyente.** Cuatro divergencias con las otras dos puertas, una de
ellas contable. Nada de esto toca la api pública ni el contrato OpenConta: lo que se ha hecho es alinear con
ellos la única puerta que se había desviado.

### Cambiado

- **`driver` se declara siempre en `diagnosticar`, `generar_asiento` y `exportar`.** Traían `"concar"` de
  fábrica y eran las únicas de las tres puertas que lo hacían: la api lo exige, el contrato ya lo declaraba
  obligatorio y la línea de comandos lo enseña en su `--help`. Un agente que olvidara el parámetro le daba un
  **Excel de CONCAR a un contribuyente de CONTASIS**, y eso no se nota hasta que el archivo ya está importado.
  **Es un cambio de comportamiento**: una llamada que hoy omita `driver` pasa a negarse. Era justo la llamada
  que salía mal.
- **Las doce herramientas contestan un `CallToolResult`**, como ya hacía `exportar`: el resultado en JSON, o el
  rechazo como «problem details» del RFC 9457 con su `clave` estable y `isError`. Antes el SDK envolvía
  cualquier excepción en un `ToolError` con el texto pegado, así que un cliente no podía ramificar por nada —y,
  peor, un error que **no** es del motor salía con su texto entero, que puede llevar una ruta interna. Por HTTP
  eso se enmascara desde siempre; esta es la puerta publicada sin autenticación.
- **`claves_previas` acepta el número como número.** La api y el esquema de la puerta HTTP admiten texto,
  entero o nulo; el MCP solo texto. El peligro no era el rechazo sino lo que hace un agente al encontrárselo:
  quitar las claves para que pase deja entrar un comprobante ya anotado en otro periodo, y eso SUNAT lo rechaza.
- **`fecha` es una fecha que puede no venir** (`format: date`), y no una cadena con `""` de fábrica.

### Añadido

- **`drivers_disponibles` también como herramienta**, sin dejar de ser el recurso `contaperu://drivers`. Es la
  única que sale por las dos vías, y es la pareja del cambio de arriba: en MCP los recursos los gobierna la
  aplicación cliente, que puede ofrecérselos al modelo o dejarlos como adjuntos que elige la persona, así que
  preguntar qué destinos hay no podía seguir dependiendo de esa decisión.
- **`validar_comprobantes` recibe `imputacion`**, que `api.revisar` y `POST /v1/revisar` ya aceptaban: una
  llave huérfana sale ahora al revisar y no al exportar.
- **El test que impide que esto vuelva.** `test_la_puerta_mcp_recibe_lo_mismo_que_la_http` compara las doce
  contra `api.OPERACIONES`, con los dos únicos renombres deliberados declarados a la vista. La causa de la
  divergencia contable era que el MCP escribía sus parámetros a mano mientras la puerta HTTP los deriva de
  `api/tabla.py`: dos fuentes para un contrato divergen solas. Con él llegan los primeros tests de `main()`.
- **El README ya no dice de memoria cuántas herramientas hay.** `test_documentacion.py` cuenta las que publica
  el servidor y las compara con lo que dicen `README.md` e `INTEGRAR.md`; decían 11 y 6 cuando eran 12 y 7.

### Retirado

- **`--transporte sse`.** Quedaba fuera del bloque que pone `stateless_http` y la defensa del `Host`, así que
  ignoraba `--dominio` en silencio y acumulaba sesiones. Nunca se documentó ni se probó, y el transporte está
  obsoleto en la especificación desde 2025-03-26. El que sirve en red es `http`, que es *streamable HTTP*.

### Documentación

- El paquete **está publicado en PyPI** desde el 19-sep-2026 y el repositorio es público. `README.md`,
  `INTEGRAR.md` y `CLAUDE.md` seguían diciendo lo contrario y recomendando instalar desde un commit de git.

## [1.2.1] — 2026-09-20

**Las dos puertas dan lo mismo.** Dos defectos que encontró el primer consumidor real al cruzar de
`contaperu.generar` a `contaperu.api`, y los dos venían de lo mismo: `preparar` se adelantaba al driver, decidiendo
cosas que son del **destino** y no del documento.

- **El resumen volvía a contar lo que se dejó fuera.** `preparar` descartaba los comprobantes excluidos antes de que
  `generar` los contara, así que `exportar_archivo` devolvía **`resumen.excluidos` siempre en 0** mientras la ruta de
  la 0.x lo contaba bien. Ese número se persiste: quien lo guardara vería cero excluidos para siempre, sin un error
  que lo delatara. Ahora `preparar` devuelve **todos** los comprobantes y quien llama selecciona —que es lo que ya
  hacían los dos, `salida.generar` y `armado.generar_asiento`—.
- **Un error en un comprobante que ese destino no lleva ya no impide el archivo.** El recibo por honorarios no va en
  el TXT del SIRE (`EXCLUYE_TIPOS`), así que su retención mal puesta no puede impedir declarar a SUNAT. La API
  pública comprobaba los errores **antes** de aplicar la regla del driver y se plantaba; la ruta de la 0.x, que
  filtra primero, dejaba salir el archivo. Lo que bloquea se mira ahora sobre lo que ese destino lleva de verdad, y
  un error en lo que **sí** va sigue deteniéndolo todo — hay un test para cada mitad.

Los dos casos entran en la batería como **la misma propiedad**: la ruta de la 0.x y la API pública tienen que
responder igual sobre el mismo documento. Es el tipo de fallo que solo aparece cuando alguien cruza la frontera de
verdad, y por eso vale más que el arreglo.

## [1.2.0] — 2026-09-19

**`api.config_aplicada`: la configuración tal como la preparan las operaciones.** La pide el primer consumidor real
del estándar, y el hueco que tapa es este: la API pública entregaba las piezas que **consumen** la configuración
aplicada y no la que la **construye**.

`asiento.faltantes_para`, `asiento.sub_diario`, `asiento.cuenta_tercero` y `asiento.lleva_centro` están en la
superficie congelada, y las cuatro reciben la configuración **ya aplicada** —plana, con la sección de su sistema
fundida en la raíz—. La forma en que se guarda es otra, anidada por sistema, y es la única que daba
`configuracion_por_defecto`. Pasarles la guardada **no falla**: devuelve vacío. Un `sub_diario` en blanco y una sigla
en blanco, que es peor que un error, porque el pre-vuelo le dice al contador que le falta algo que sí tiene.

**Exportar no la necesita y no cambia**: ahí se sigue entregando la configuración como se guarda y el motor la aplica
por dentro. Esto es para quien hace su propio pre-vuelo —decir qué falta ANTES de generar el archivo, o pintar una
pantalla con lo que está configurado—, que es lo que hace cualquier ERP con una pantalla de revisión delante.

La imputación llega como en cualquier operación, en el bloque `imputaciones` del documento o por el argumento, nunca
las dos, y con las mismas comprobaciones. **Una imputación exige el documento**: sin los comprobantes no hay contra
qué casar las llaves, y aceptarla a ciegas devolvería el agujero que esas comprobaciones existen para tapar.

**No sale por HTTP ni por MCP, y es una decisión, no un olvido** (`api/tabla.py`): solo le sirve a quien puede llamar
a las funciones que la consumen, y esas son de la librería. Por esas dos puertas la misma pregunta ya tiene una
respuesta mejor —`diagnosticar`, que dice qué falta y a quién pedírselo— sin que nadie tenga que interpretar una
configuración.

Sube a **1.2.0** y no a 1.1.1 porque un nombre público nuevo es una funcionalidad, no un arreglo. Nada más cambia: la
superficie congelada gana una línea y ninguna firma se toca.

## [1.1.0] — 2026-09-19

**El estándar de datos llega a `open-accounting` 1.0**, su primera versión estable, y con ella un compromiso: nada de
lo que existe se quita ni cambia de significado hasta una 2.0. Lo que hace sostenible esa promesa entra en esta misma
versión — los catálogos, que crecen sin tocar el esquema, y las enmiendas, donde cada cambio queda con su
compatibilidad y su test.

Tres cosas cambian en el documento. **La imputación viaja dentro**, así que un archivo guardado explica su propio
asiento. **Cada línea del asiento lleva su `clase`** —derivada del primer dígito de la cuenta, no del rol—, así que una
línea suelta se entiende sin mirar de qué libro salió. Y **`rol` y `libro.tipo` salen del esquema a catálogos
publicados**, así que el día que entre un hecho nuevo sus valores no cuesten otra versión.

La librería sube a **1.1.0** en la misma tanda, y no por conveniencia: `"1.0"` es prefijo de `"1.0.0"`, y ahí es donde
los dos relojes se confunden. Ahora un test lo prohíbe.

**El motor no acepta documentos de la 0.3**: nadie de fuera los escribía todavía, así que se hizo la limpieza en vez de
cargar con dos caminos en el lector. El Excel de CONCAR validado no cambia ni una celda, y **ninguna huella emitida se
mueve**.


### Añadido
- **La batería de conformidad del estándar** (`estandar/conformidad/`, hito E2), para que un tercero compruebe que lo
  que produce es correcto **sin escribirle a nadie**. Dos juegos: los casos de esquema, con la forma de la *JSON Schema
  Test Suite* (`{description, data, valid}`), que se corren con cualquier validador de draft 2020-12 y **sin el
  motor**; y los casos de `diagnosticar`, con su documento, su destino y lo que se espera. **Los corre la batería de
  aquí**: si el motor no pasa su propia conformidad, no la pasa nadie. Casi todos los casos salen de algo que se
  equivocó de verdad al escribir esta versión.
- **`clase` en cada línea del asiento** —`activo`, `pasivo`, `patrimonio`, `ingreso`, `gasto`—, **obligatoria** desde
  `open-accounting` 1.0. Es lo único que un ERP de fuera entiende sin conocer el PCGE: hasta ahora los roles
  `principal` y `tercero` solo significaban algo mirando `libro.tipo` —en una compra `principal` es el gasto y en una
  venta el ingreso—, y la línea que recibe un sistema de fuera es justo eso, una línea suelta. Son los cinco valores
  idénticos en QuickBooks, Xero, Merge y Rutter.
- **La clase sale del primer dígito de la cuenta**, que es el elemento del PCGE (`contaperu/pcge/clases.py`): 1, 2 y 3
  son `activo`; el 4, `pasivo`; el 5, `patrimonio`; el 6 y el **9** —quien imputa por destino y no por naturaleza—,
  `gasto`; el 7, `ingreso`. **No sale del rol**, y el caso que lo prueba es diario: una compra de mercadería imputada
  a `201101` tiene `rol: principal` y es un **activo**; deducirla del rol daría `gasto` en miles de facturas al mes.
  Consecuencia: el IGV (`401111`, elemento 4) es `pasivo`, y con `debe_haber: D` la línea dice exactamente lo que pasa
  —reduce un tributo por pagar, que es el crédito fiscal—; llamarlo `activo` al debe afirmaría otra cosa.
- **Los elementos 8 y 0 no tienen clase, y no se fuerzan**: son de cierre y de control. Una imputación a una de esas
  cuentas no genera asiento y se dice con su motivo (`sin_clase` en la tabla de faltas, que se le pide al contador
  porque es quien eligió la cuenta). Las cinco clases siguen siendo cinco, que es lo que las hace universales.
  **Se miran TODAS las cuentas del asiento**, no solo la de la base: la del tercero, la del IGV, la de la retención y
  la de la detracción vienen de la imputación y de la configuración, y con solo la base el diagnóstico decía
  `listo_para_exportar: true` mientras el archivo que salía llevaba una línea **sin `clase`** —un documento que el
  propio esquema del estándar rechaza, y sin un aviso—. Lo enumera `resolucion.cuentas_del_asiento`, un test lo ata a
  las líneas que arma el motor de verdad, y la fábrica de líneas se planta si alguna vez se separan.
- **El lector de una línea exige la `clase` y la comprueba contra su cuenta** (`asiento.LineaDiario.de_dict`). Sin eso
  el motor era más laxo que el esquema que publica —que la pide en `required`—, y sobre todo: que la clase pueda quedar
  **fuera de la huella** se sostiene en que no puede contradecir a su cuenta, que sí entra. También en el esquema, la
  `clase` pide `minLength: 1`: `required` sola no atrapaba la clase vacía, porque el texto vacío es un texto. Y una
  equivalencia del PCGE no puede llevar a una cuenta sin clase (`pcge.cargar_equivalencias`), que era el único sitio
  desde donde podía salir una línea con la clase contradiciendo a su cuenta.
- **El CSV gana dos columnas al final**, `clase` y `doc_id_externo`, sin mover las de siempre. **Cambia los bytes de
  esa salida**; el Excel de CONCAR y el registro de CONTASIS no cambian ni una celda.
- **La imputación viaja DENTRO del documento** (decisión de John del 18-sep-2026), en el bloque `imputaciones` de la
  raíz del estándar, llaveado por el `id_externo` de cada comprobante: un archivo guardado explica su propio asiento,
  que antes no podía porque las cuentas llegaban solo como argumento de la llamada. **El argumento `imputacion` sigue
  valiendo** para quien ya integraba así, y **las dos formas a la vez se rechazan**: adivinar cuál manda sería elegir
  en silencio la cuenta de un comprobante. Un test comprueba que las dos vías dan exactamente lo mismo por `revisar`,
  `diagnosticar`, `generar_asiento` y `exportar`, porque una vía que ignorara el bloque contabilizaría con la cuenta
  por defecto sin decir nada.
- **`id_externo` obligatorio cuando el documento trae `imputaciones`**, con un condicional en el esquema: sin la llave
  no hay con qué casar la decisión. Un documento sin imputaciones no lo pide, así que nada de lo que ya valía deja de
  valer. Y el motor añade lo que el esquema no puede expresar: **ningún `id_externo` repetido**. Las dos
  comprobaciones valen solo por la vía del documento; por el argumento se puede seguir imputando 3 de 10 comprobantes
  con los otros 7 sin id, y esa es la única asimetría entre las dos vías.
- **`documento.id_externo` en cada línea del asiento**: el id con el que el sistema que **produjo** el comprobante lo
  conoce, para que la línea enlace con su comprobante y su imputación sin depender de la serie y el número, que son
  la identidad tributaria y no la del sistema. Es el papel que cumplen `SourceID` en Xero y `SourceDocumentID` en
  SAF-T. No confundirlo con `id_en_destino`, reservado para el id que le pone el sistema que **recibe** el asiento
  ([enmienda 0001](estandar/enmiendas/0001-id-en-destino.md)).
- **Las enmiendas del estándar** (`estandar/enmiendas/`, hito E1): una por cambio, con su estado, su compatibilidad,
  su caso real, su fuente y el test que la sostiene. Entran los siete nombres que estaban reservados en el LEEME, y
  el primero ya renombrado — `linea.id_externo` pasa a **`linea.id_en_destino`** antes de existir, para que no se
  confunda con el campo nuevo de la línea. `tests/test_enmiendas.py` hace cumplir el criterio de salida del hito:
  cada reservado tiene su enmienda y una enmienda `final` cita un test que existe.
- **La gobernanza de los catálogos**, en `estandar/LEEME.md`: quién aprueba un valor nuevo, cómo se propone, qué se
  responde, y que un valor publicado no se quita ni cambia de significado. Con lo que **no** se gobierna dicho
  también: los catálogos de SUNAT se copian de la norma.

### Cambiado
- **Cambio de comportamiento: una llave de imputación que nombra a dos comprobantes se rechaza también cuando la
  imputación llega por el argumento.** Hasta ahora eso pasaba en silencio y la misma cuenta se aplicaba a los dos, con
  las dos líneas llevando un `documento.id_externo` que no dice de cuál vienen. Se cierra ahora porque el `id_externo`
  pasa a ser el enlace oficial entre la línea, el comprobante y su imputación. El alcance no es el mismo por las dos
  vías, y es a propósito: en el documento no puede repetirse ningún id —lo pide el condicional del esquema—, y por el
  argumento solo los que la imputación nombra, porque ahí se sigue pudiendo imputar 3 de 10.
- **`rol` y `libro.tipo` salen del esquema a catálogos publicados** (`estandar/catalogos.json`, junto al esquema y
  citable por la URL del tag del estándar), con `clases` al lado. Vivían como enums cerrados **y repetidos** —`ROLES`
  en `asiento/motor.py` y `TIPOS_LIBRO` en `modelo.py`—, sin ningún test que comparara las copias; ahora hay una sola
  fuente (`contaperu/vocabulario.py`) y un test que la ata al código y al esquema. **Los valores no cambian:** los seis
  roles son los de compras y ventas, y abrir el catálogo es para que un hecho nuevo traiga los suyos sin subir la
  versión, no para que estos crezcan. Se sirven en `api.catalogos_del_estandar()`, en `GET /v1/catalogos/estandar` y en
  el recurso MCP `contaperu://catalogos/estandar`, aparte de los de SUNAT, que se copian de la norma y no se gobiernan.
- **Un `libro.tipo` fuera del catálogo lo rechaza el modelo, no el esquema.** El rechazo no desaparece: cambia de
  sitio, porque el esquema ya no enumera. Y es a propósito que `libro.tipo` **no** degrade como el `rol`: quien recibe
  un registro que no conoce no puede adivinar qué hacer con él, así que quien degrada es el destino — el driver que no
  lo declara en sus `FORMATOS` lo rechaza limpio.
- **`_datos.del_estandar(ruta)`**: la doble búsqueda de un archivo del estándar —dentro del paquete instalado o en la
  raíz del repositorio— estaba escrita solo para el esquema. Ahora está una vez, y un archivo nuevo en `estandar/`
  necesita su línea de `force-include` y nada más.
- **`pcge.adaptar` re-deriva la clase al reescribir una cuenta.** Antes solo cambiaba el número, así que un mapeo que
  cruzara de elemento dejaba la línea con una clase que su cuenta contradice — justo lo que el motor promete rechazar,
  y lo que sostiene que la clase quede fuera de la huella.
- **La vuelta desde el Excel de CONCAR también deriva la clase** (`drivers/concar/desde_fila`): CONCAR no lleva una
  columna de clase —no le hace falta, su plan de cuentas vive en su sistema—, así que al volver a línea neutral se
  deriva de la cuenta. Sin eso, un documento reconstruido desde un archivo importado no validaría.
- **El driver neutral se llama `asiento_neutral`** (antes `open_accounting`, que era el nombre del estándar y hacía
  tropezar: uno es el formato que entra y el otro una de las salidas). Cambian el valor de `driver`, el formato
  `asiento_neutral_json` y el nombre del archivo que produce. Nada publicado llevó el nombre viejo. **La clave
  `open_accounting` del documento no cambia.**
- **La huella del asiento deja fuera `clase` y `documento.id_externo`**, además del `correlativo` que ya excluía, y
  `SIN` pasa a admitir rutas con punto para alcanzar un campo de un bloque. **Ninguna huella emitida cambia**: los
  tres campos quedan fuera precisamente porque no cambian el contenido contable, y `tests/test_huella.py` sigue
  fijando los mismos valores literales. El `id_externo` es el caso que la huella existe para atajar — al reexportar
  tras un «deshacer» la aplicación recrea sus filas con ids nuevos, así que con el id dentro el aviso de lote
  repetido se apagaría justo cuando hace falta.
- **La tabla de detracciones vive en el motor** (`contaperu/datos/sunat/detracciones.json`, decisión de John del
  15-sep-2026): el código, el nombre y la tasa de cada detracción, con su fuente, iguales para todos. El ERP que integra
  el motor la sobreescribe en lo general de su configuración: `detraccion_tasas` cambia una tasa o suma un código
  (`null`: se reconoce sin tasa), y `detraccion_nombres` cambia el nombre de uno que ya está. Por eso las dos claves
  **vienen vacías** en `configuracion_por_defecto()`, y una configuración guardada con los 14 códigos de la 1.0 da
  exactamente lo mismo. Lo que ya no se puede es **reconocer menos códigos** que la tabla quitándolos de la
  configuración: sobreescribir cambia o suma, no quita. `detraccion_codigos`, el código interno de cada sistema, sigue
  en la sección de ese sistema.
- **`exportar` y `generar_asiento` dejan en blanco la detracción que la tabla no reconoce**, como ya hacían `revisar` y
  `diagnosticar`: un mismo documento da la misma respuesta por cualquier operación. Una factura con un código que no
  está en la tabla va al sub-diario de compras y no al de detracciones: en el Excel de CONCAR, el caso
  `detraccion_codigo_sin_tasa` (código 031) pasa del 10 al 11 por el camino de exportar. La vista previa de
  `filas_de_comprobante` y su snapshot no cambian.
- **`diagnosticar` escribe el serie-número como la línea del asiento de ese destino** (`asiento.serie_numero_de`): el
  número sin ceros a la izquierda cuando el destino los quita, así un comprobante se nombra igual en el diagnóstico y en
  el archivo. Cierra el punto «a confirmar» del hito 0.8.

### Añadido
- `detracciones.tabla_del_motor()` y `detracciones.tabla_de_detracciones(config)`. `api.catalogos_sunat()` lleva
  `detracciones`, la tabla del motor con su fuente, para que una pantalla nombre cada código aunque el ERP no
  sobreescriba nada (también en `contaperu://catalogos/sunat` y `GET /v1/catalogos/sunat`).
- `asiento.serie_numero_de(comprobante, opciones)`.
- **Los tres grupos de destinos del motor en el código**: `drivers.contrato.GRUPOS` y `grupo(modulo)` presentan cada
  canal como **SIRE** (`tributario`), **Legacy** (`legacy`) o **ERP** (`intercambio`), y `drivers_disponibles` suma
  `grupo` a cada driver (también en `contaperu://drivers` y `GET /v1/drivers`). Los canales no cambian: siguen siendo la
  regla del contrato.
- **`contaperu verificar-driver mi_paquete.mi_driver`** y `api.verificar_driver`: un driver propio contra el contrato
  antes de registrarlo, con su forma, su canal, su grupo, lo que le falta y los avisos con que el registro lo aceptaría
  en la 1.x. Sale con 0 si cumple, 1 si le falta algo y 2 si no se puede importar. Importa código por su nombre, así
  que no está en la tabla de operaciones: nunca se expone por HTTP ni por MCP.
- **El driver `asiento_neutral`, la salida para los ERP que vienen**: el documento del estándar con su asiento **sin
  vocabulario legacy** —sin sub-diario ni correlativo, sin la sigla del documento ni de su referencia, y con la
  detracción sobre el propio comprobante en vez del documento comodín `DR`/`9999999999`—, con el `rol` de cada línea y
  el código SUNAT. La contabilidad es la de CONCAR: las mismas cuentas, sentidos, importes y roles, en el mismo orden
  (`tests/test_driver_asiento_neutral.py`). Un tipo sin sigla no lo detiene y `diagnosticar` no le mira vocabulario
  legacy. Lo hace posible el atributo nuevo del contrato **`VOCABULARIO`** (`legacy` por defecto, o `neutral`), que
  `drivers_disponibles` también dice; un driver neutral es de canal `intercambio`, no declara claves legacy y el
  núcleo solo le exige la cuenta. `asiento.lineas_del_comprobante` y `lineas_e_indice_del_libro` aceptan
  `vocabulario`. CONCAR, CONTASIS, el CSV y sus snapshots no cambian.
- **Drivers declarativos para formatos simples** (`drivers.kit.columnas`): un CSV o un TXT de columnas se describe como
  una tabla de `ColumnaDeLinea` —cabecera, campo de la línea neutral que la llena y su **fuente**, obligatoria— en
  `COLUMNAS_DE_LINEA`, y `escribir_csv` lo escribe, sin código de proyección. El contrato examina la tabla. El driver
  CSV de serie pasa a estar escrito así y sale byte a byte igual; su `COLUMNAS` de pares (ruta, cabecera) se conserva
  para quien lo lea. Declarar el largo de una columna y negarse con `no_caben` queda para cuando un formato real lo
  pida: los largos se miden en la línea, y `no_caben` recibe los comprobantes.
- **Los catálogos de SUNAT viven en datos, con su fuente** (`contaperu/datos/sunat/catalogos.json`, primer paso del
  hito C1): los tipos de comprobante, los documentos de identidad y las monedas dejan de estar escritos a mano en
  `catalogos.py`, que los lee con los mismos nombres, tipos y valores (un test congela los de la 1.0). `catalogos.FUENTES`
  y `api.catalogos_sunat()["fuentes"]` dicen de dónde sale cada uno. Los códigos de retorno y las reglas de validación
  de SUNAT esperan su hoja oficial, y el código SUNAT en cada observación (C2), las enmiendas del estándar (E1).

## [1.0.0] — 2026-09-14

**La 1.0.0**, probada antes como la candidata **1.0.0rc1**. La 1.0 fija una API pública estable (`contaperu.api`) y deja las rutas de la 0.10 funcionando con aviso de obsoleto durante toda la 1.x; ordena el motor en capas que un test hace cumplir, con una sola preparación para diagnosticar, generar el asiento y exportar; separa la salida hacia los sistemas legacy (drivers por canal) de la puerta de entrada para ERPs nuevos (servidor HTTP y contrato OpenConta); y cumple la Fase 0 de la hoja de ruta. El Excel de CONCAR validado no cambia. El detalle de cada cambio entra aquí con su commit.

### Añadido
- **`ErrorContaperu`** (`contaperu.errores`): la base común de todas las excepciones del motor, con una `clave` estable
  por clase («sin_cuenta», «configuracion_invalida», «xml_invalido»). Las excepciones de siempre conservan sus bases:
  atraparlas como en la 0.10 sigue funcionando.
- **`RutaObsoleta`**: el aviso con que las rutas de la 0.10 que cambian de sitio dicen qué usar. Avisa al usar la ruta,
  no al importar el módulo, y se silencia con `warnings.filterwarnings("ignore", category=contaperu.RutaObsoleta)`.
- `Libro.a_dict` y `Libro.de_dict`, `LineaDiario.de_dict` (rechaza claves ajenas y un sentido que no es D ni H),
  `modelo.numero_sin_ceros`, `asiento.numerar_en_orden` (el número de cada comprobante en su posición, sin depender del
  `id()` de los objetos), `comparar_sire.leer_bytes` y `pcge.adaptar(lineas, datos=...)`.
- `modelo.identidad_de`: la identidad estable del comprobante del hito 0.0 (RUC y tipo del libro, tipo, serie y número
  sin ceros; en compras, el proveedor). Todavía no la usa ninguna salida.
- Una red de seguridad de tests antes de mover nada: la superficie pública de la 0.10 congelada, lo que usa
  `contab-core`, la respuesta de la fachada por documento y destino, el Excel de CONCAR por el camino de producción
  caso a caso y la forma de las hojas de Excel.
- `tests/test_capas.py`: cada módulo pertenece a una capa y solo importa de las de abajo; el núcleo y los drivers no
  abren archivos (hito 0.5); el acoplamiento con lo peruano queda congelado y visible (hito J0).

- **`contaperu.api`**, la API pública de la 1.0: `leer_xml`, `leer_propuesta_sire`, `leer_archivos`, `documento_de`,
  `revisar`, `normalizar_detracciones`, `diagnosticar`, `generar_asiento`, `exportar`, `exportar_archivo` (el archivo
  en bytes, como `Exportado`), `cuadrar`, `buscar_cuenta_pcge`, `adaptar_pcge`, la configuración, los drivers y
  catálogos disponibles, el esquema del estándar, `comparar_sire` y todos los errores. **El documento va primero y lo
  demás por su nombre, y `driver` no tiene valor por defecto.** Su superficie queda congelada con su firma
  (`tests/test_superficie_publica.py`), junto con los nombres del nivel de extensión.
- `api.OPERACIONES`: cada operación con la ruta HTTP y el nombre del MCP por los que se expone. Es la fuente de las
  puertas; un test comprueba que el MCP expone exactamente esas herramientas y recursos.
- `api.problema(error)`: un error como «problem details» del RFC 9457, con su `clave`; lo que no es un error del motor no
  enseña su texto.
- `contaperu.pipeline` (interno): la preparación, la lectura, la selección, el armado del asiento, la salida y el
  diagnóstico, cada uno en su módulo y escritos una sola vez.
- `contaperu.puertas`: la CLI y el servidor MCP, que hablan solo con la api, y lo que comparten (topes y nombres de host
  permitidos). `test_capas` lo hace cumplir y la lista de excepciones queda vacía.

- **El canal de cada driver** (`CANAL`): a quién se entrega lo que sale. `legacy`, un sistema contable instalado que
  importa un archivo (CONCAR, CONTASIS); `tributario`, un registro que se presenta a SUNAT (el SIRE); `intercambio`, un
  formato neutral (el CSV). El contrato hace cumplir las reglas de cada uno y rechaza `api_erp`, reservado para escribir
  en la API de un ERP moderno (hito A5). `api.drivers_disponibles` y el recurso `contaperu://drivers` dicen el canal.
- **El índice del asiento** (`asiento.indice`, hito 0.4 en el motor): `asiento.lineas_e_indice_del_libro` devuelve,
  con las líneas, qué tramo es de qué comprobante y una `Cabecera` con sus hechos (identidad, contraparte, glosa,
  importes), fuera de las líneas y de la huella. Un driver `desde_lineas` que acepta `indice` lo recibe.
- `drivers.kit`: lo que comparten los drivers —`Opciones`, `OpcionesArchivo` para un driver de archivo nuevo, el formato
  de texto, las celdas y el libro de Excel—.
- `drivers.contrato.canal`, `declara_canal`, `acepta_indice`, `CANALES` y `CANALES_RESERVADOS`;
  `asiento.MONEDAS_CODIGO`, la única clave de la sección de un sistema que lee el núcleo, con nombre.
- Un driver de prueba de asientos por JSON (`tests/drivers_de_prueba/diario_json.py`), de canal `legacy`, con índice y
  `no_caben`: prueba que el contrato ya cubre lo que pedirá STARSOFT, sin publicar ningún driver.

- **`claves_previas` por las tres puertas** (hito 0.1): `api.revisar`, `diagnosticar`, `generar_asiento`, `exportar` y
  `exportar_archivo`, las herramientas del MCP y `--claves-previas` en `contaperu desde-json` y `diagnosticar`. Lo ya
  anotado en otros periodos del mismo RUC viaja como `[tipo_cp, serie, numero, contraparte_doc]`, se normaliza igual
  que la clave del comprobante («00000123» casa con «123») y lo que coincide sale con `DUPLICADO_PERIODO_ANTERIOR`,
  que se pide al contador. Tope: `api.MAXIMO_CLAVES_PREVIAS`, 50 000; por encima, `DocumentoInvalido`.
- **La identidad de un comprobante, escrita** (hito 0.0, `estandar/LEEME.md`): el RUC y el tipo del libro, más el
  tipo, la serie y el número sin ceros; en compras, el documento del proveedor; en ventas, no el del cliente; nunca el
  periodo.

- **Cada comprobante en la respuesta** (hito 0.4): `_asiento.comprobantes` y `_exportacion.comprobantes` dicen de
  cada uno su identidad, el tramo `[desde, hasta)` de las líneas del asiento que le toca y la huella de ese tramo. Los
  tramos son una partición exacta y cada uno cuadra; la huella de la tanda no cambia. En un registro (el SIRE,
  CONTASIS), solo la identidad. `Exportado.por_comprobante` lo lleva en Python.
- **`motor`** (hito B2): la versión de la librería que produjo la respuesta, en `_asiento` y `_exportacion`, fuera de
  toda huella.

- **Anotaciones MCP** (hito 0.2): las once herramientas se anuncian con `readOnlyHint: true` y `openWorldHint: false`,
  así un cliente puede llamarlas sin pedir confirmación por un efecto que no tienen.

- **OpenConta** (hito B3): el contrato de la puerta HTTP, en formato OpenAPI 3.1, generado desde `api.OPERACIONES` y
  versionado en `contaperu/api/openconta.json` (`api.contrato_openconta()`). Cada operación con su cuerpo, su salida y sus
  rechazos RFC 9457; los esquemas del estándar y de la api, en `components.schemas`; sin `servers`.
  `herramientas/generar_openconta.py` lo reescribe y, con `--comprobar`, falla si no está al día; un test exige que
  regenerarlo no cambie ni un byte, que las respuestas reales validen contra su salida y los documentos de ejemplo
  contra su entrada.
- **La tabla de operaciones declara su entrada y su salida** (hito B1): cada `Operacion` trae `entrada`, el JSON Schema
  2020-12 de sus parámetros sacado de su firma, y `esquema_de_salida`, con `$ref` al esquema del estándar. Los esquemas
  de las salidas viajan en `contaperu/api/esquemas/`.
- **El esquema de la respuesta de `diagnosticar`** (hito B2), también en la forma de una configuración que no se puede
  aplicar: `api.esquema_diagnostico()` y el recurso `contaperu://esquemas/diagnostico`. El SDK del MCP no deja
  declararlo como `outputSchema` de la herramienta sin cambiar lo que responde.

- **La puerta HTTP** (hito B4): `contaperu-http`, con el extra `contaperu[http]` (Starlette y uvicorn). Cada operación
  de `api.OPERACIONES` es una ruta —`POST /v1/exportar`, `GET /v1/drivers`…—, más `/salud` y `/openconta.json`, que
  sirve el contrato. Sin estado; comparte con el MCP la defensa del `Host` (421 a un nombre que no se declaró con
  `--dominio`) y los topes: el cuerpo se lee por trozos y se corta a 10 MiB (413), y el archivo que devuelve
  `exportar`, a 4 MiB. Los rechazos son RFC 9457: 400 cuerpo mal formado, 422 con la `clave` del error, 500 sin
  detalle. `puertas.servidor_http.crear_app` la da como aplicación ASGI. Las tres puertas dan el mismo documento y el
  mismo diagnóstico.

- **`INTEGRAR.md`** (hito B6): cómo integrar el motor en un ERP —qué puerta elegir, la librería, la CLI por lotes, HTTP
  con OpenConta, el MCP, un driver propio en sus dos niveles y lo que promete la 1.x—. Sus ejemplos se ejecutan en la
  batería (`tests/test_integrar.py`).
- CI: la batería también en Windows con Python 3.12; comprobar que OpenConta está al día; un trabajo que construye la
  rueda, la instala en un entorno limpio y arranca los tres comandos con sus datos empaquetados. Publicar una versión
  es empujar su tag: `release.yml` corre la batería en ese commit, comprueba que la etiqueta sea `v` más la versión del
  código y que el CHANGELOG la traiga fechada, pasa `twine check` y crea la Release de GitHub con la rueda, el sdist y
  `SHA256SUMS`. PyPI va aparte y a mano.

### Cambiado
- **Un ZIP ya no se descomprime sin tope.** `archivos.expandir` y la propuesta del SIRE dentro de su ZIP leen cada
  entrada con tres topes (`lectores/_zip.py`):
  - 64 MB por archivo descomprimido;
  - 128 MB por ZIP;
  - una proporción de compresión de 200 a 1.

  Lo que pasa de uno queda como error del lote, con su motivo, y el resto sigue; en la propuesta del SIRE es
  `SireInvalido`. Antes, un ZIP de unos kilobytes podía expandirse hasta agotar la memoria de quien lo abría.
- **La puerta HTTP limita sus conexiones.** Atiende a lo sumo 16 peticiones a la vez (503 si llegan más) y cierra a los
  5 segundos una conexión inactiva (`puertas/comun.py`). El tiempo para leer una petición lenta lo pone el proxy, como
  explica `INTEGRAR.md`.
- **Importar `contaperu` ya no carga todos sus submódulos**: cada uno se importa la primera vez que se pide, así que
  `import contaperu.modelo` no arrastra los drivers ni openpyxl. `from contaperu import asiento` funciona igual.
- El registro de drivers busca los de terceros la primera vez que alguien lo mira, no al importar el paquete.
- **El núcleo no abre archivos** (hito 0.5): el catálogo y la tabla del PCGE se leen como datos empaquetados
  (`contaperu/_datos.py`, con `importlib.resources`), y la CLI lee el disco antes de comparar con el SIRE.
- `igv` deja de importar la validación entera por una constante: la tolerancia vive en `catalogos.TOLERANCIA_IGV`
  (`validar.TOLERANCIA` e `igv.TOLERANCIA` siguen siendo el mismo valor).
- El asiento deja de depender de las opciones de los drivers: `lineas_del_comprobante` y `lineas_del_libro` leen
  `sin_ceros` de las opciones que lleguen, y sin opciones quitan los ceros como siempre.

- **La CLI habla solo con la api.** `contaperu desde-json` revisa siempre el documento, la imputación y cada comprobante
  —`--revisar` ahora solo enseña la tabla—, y un rechazo se imprime con el mensaje de la api. Un documento o una
  imputación que no se pueden usar responden con el código 2 y el motivo en una sola línea; en `contaperu generar`, un
  RUC o un periodo mal escritos también, en vez de un traceback.
- Los comandos `contaperu` y `contaperu-mcp` arrancan desde `contaperu.puertas`. Las herramientas y los recursos del MCP
  conservan sus nombres, sus argumentos y sus respuestas.
- `api.revisar` acepta la `imputacion` y comprueba que cada una hable de un documento que está.

- **CONCAR pasa a la forma `desde_lineas`** y la orquestación del asiento queda en un solo sitio, el pipeline. El
  Excel no cambia ni una celda: la glosa de la columna F y la tasa de la AO salen de la cabecera del comprobante, y la
  AO se sigue redondeando una sola vez desde su IGV y su base (IGV 175.00 sobre 1000.03 da 17, no 18). El resumen
  conserva sus claves y sus valores; el desborde de un sub-diario se detecta igual, antes de escribir.
- **`no_caben` detiene también a un driver `desde_lineas`**, antes de armar el asiento; hasta ahora solo lo hacía con
  la forma `desde_comprobantes`. Ningún driver de serie de asientos lo declara, así que sus salidas no cambian.
- Un driver de terceros sin `CANAL` se registra con un `AvisoDriver` y se trata como `legacy`; uno con la forma
  `construir` sigue exportando, con un `AvisoDriver`.
- CONTASIS y CONCAR escriben su Excel con el kit común. `drivers.csv.CANAL`, `drivers.sire.CANAL` y
  `drivers.sire.txt.columnas_igv_compras`, que vivía en `formato`.

- **En ventas, dos comprobantes con el mismo tipo, serie y número son el mismo aunque el cliente difiera**:
  `validar.revisar` los marca como duplicados, también contra las claves previas. Es la identidad del hito 0.0; en
  compras no cambia nada. `validar.marcar_duplicados` recibe `sin_contraparte` para decidirlo y por defecto hace lo de
  siempre.

- **`generar_asiento` exige lo del destino**: es `exportar` sin escribir el archivo. Deja fuera los excluidos, los
  duplicados y lo que ese destino no lleva, y se niega por lo que su driver exige —en CONCAR, el centro de costo donde
  la cuenta lo lleva y una moneda con código— y por lo que no cabe en su formato. Mirar sin exigir es `diagnosticar`, o
  `generar_asiento` hacia el CSV. El desborde de un sub-diario no se lanza: queda en `_asiento.sub_diarios`.

- **El tipo de cambio y la tasa de la detracción viajan como texto exacto en la línea neutral** (hito 0.6):
  `"3.550"` y `"4"` en vez de `3.55` y `4.0`, y `float` solo al escribir la celda. El Excel de CONCAR no cambia. Cambian,
  y es a propósito, la huella de las tandas en dólares o con detracción —una huella guardada con la 0.10 para esas
  tandas no coincide con la nueva; la de soles, sí— y cómo se escriben esas dos columnas en el CSV. El camino inverso
  (`drivers.concar.a_lineas`) también devuelve texto.

- **`diagnosticar` cuenta igual lo que saldría** (hito 0.8): `totales.saldrian` es el largo de la lista `saldrian`;
  hasta ahora contaba también los comprobantes que bloquean.
- **`diagnosticar` no suma soles con dólares** en `resumen_por_contraparte` (hito 0.8): cada contraparte trae
  `por_moneda`, con un total por moneda, y `total` y `moneda` son los de la primera moneda en que aparece. El
  serie-número sigue escribiéndose como en el documento, con sus ceros: igualarlo al de la línea queda por confirmar.

- **Un PDF o una foto enviados a `leer_xml` cuentan como pendientes de leer** (hito 0.7): `_lectura.pendientes_de_leer`
  sube en uno y no aparece un «XML inválido». El motor reconoce el PDF, el JPEG, el PNG y el WEBP por sus primeros
  bytes, porque lo que llega por un protocolo no trae nombre de archivo.

- **El CSV lleva tres columnas más al final** (B5): `rol`, `doc_tipo_cp` y `ref_tipo_cp`, lo que un driver necesita
  para traducir sin adivinar. Las columnas de siempre no se mueven.

- `estandar/LEEME.md`, «La detracción, que ocurre en dos tiempos» (hito 0.3): ya no dice que el asiento «puede
  regenerarse» con el número de la constancia. En un destino que suma lo importado, regenerarlo duplica; el segundo
  tiempo es una decisión contable que entrará con su fuente y un archivo real.

- **El TXT del SIRE no usa `assert`.** Una nota de crédito cuyo descuento cambiaría de signo el campo 15 o el 17 del
  RVIE se niega con `CampoCambiaDeSigno`, un `NoExportable` que trae la nota, en vez de un `AssertionError` que
  `python -O` se saltaba. Un test impide `assert` en todo el paquete.

- El extra `mcp` pide `mcp>=1.30`, la versión más antigua con la que se probó el servidor (el `>=1.2` de antes no
  tenía las anotaciones ni la defensa del Host que ya usaba). Un trabajo de CI, `minimos`, instala ese mínimo tal cual.

- La imagen de Docker instala también la puerta HTTP y expone el 8080; su `CMD` sigue siendo `contaperu-mcp`.

- **Versión 1.0.0** (antes, la candidata 1.0.0rc1) y `Development Status :: 5 - Production/Stable`. `README.md`, `ARQUITECTURA.md` (las capas, el
  pipeline, el contrato v1 con sus canales, «STARSOFT: qué se sabe y qué falta» y lo que queda preparado),
  `CONTRIBUTING.md`, `CLAUDE.md`, `SECURITY.md` (la política de la 1.x) y la hoja de ruta, con sus hitos cumplidos,
  describen la 1.0.

### Obsoleto
- `comparar_sire.leer(ruta)`, `pcge.cargar_equivalencias(ruta)` y `pcge.adaptar(lineas, ruta)`: siguen funcionando y
  avisan; se pasan los bytes o el diccionario. `asiento.motor.Opciones` y `asiento.motor.formatear_numero` siguen
  resolviendo desde ahí, con aviso.
- **`contaperu.operaciones`** (todo el módulo): sigue funcionando con las firmas y los valores por defecto de la 0.10 y
  avisa con la ruta nueva, `contaperu.api`. `contaperu.generar`: `api.exportar_archivo`, `api.Exportado` y
  `api.ErroresBloqueantes`. `contaperu.cli` y `contaperu.servidor_mcp`: `contaperu.puertas.cli` y
  `contaperu.puertas.servidor_mcp`. Son el mismo objeto por las dos rutas (`generar.Exportado is api.Exportado`).
- **`drivers.concar.construir`** (y `drivers.concar.xlsx.construir`): da las mismas celdas y el mismo resumen y avisa;
  el Excel de CONCAR se pide a `api.exportar_archivo`. **`contaperu.formato`** entero: `contaperu.drivers.kit`.
  La forma `construir` de un driver de terceros se retira en la 2.0.

### Cómo migrar desde la 0.10

Nada deja de funcionar: cada ruta de la 0.10 resuelve al mismo objeto, con su firma, y avisa con `RutaObsoleta` qué usar.
Para silenciar el aviso mientras se migra: `warnings.filterwarnings("ignore", category=contaperu.RutaObsoleta)`.

| En la 0.10 | En la 1.0 |
|---|---|
| `from contaperu import operaciones as op` | `from contaperu import api` |
| `op.exportar(doc, "concar", config, correlativos)` | `api.exportar(doc, driver="concar", configuracion=config, correlativos=correlativos)` |
| `op.generar_asiento(doc, config, None, False, imputacion, "csv")` | `api.generar_asiento(doc, driver="csv", configuracion=config, imputacion=imputacion)` |
| `op.diagnosticar(doc, config, driver="concar")` | `api.diagnosticar(doc, driver="concar", configuracion=config)` |
| `op.revisar(doc, config)` · `op.leer_xml(contenido, libro, True)` | `api.revisar(doc, configuracion=config)` · `api.leer_xml(contenido, libro, es_base64=True)` |
| `op.documento(libro, comprobantes)` | `api.documento_de(libro, comprobantes)` |
| `op.config_aplicada`, `op.con_imputacion`, `op.libro_de`, `op.comprobantes_de` | dentro de cada operación; el paso suelto está en `contaperu.pipeline.preparacion`, que es interno |
| `generar.generar(libro, comprobantes, "concar", config=..., correlativos=...)` | `api.exportar_archivo(documento, driver="concar", configuracion=...)` |
| `generar.Exportado`, `generar.ErroresBloqueantes`, `op.DocumentoInvalido` | `api.Exportado`, `api.ErroresBloqueantes`, `api.DocumentoInvalido` |
| `drivers.concar.construir(...)` | `api.exportar_archivo`; un driver nuevo, `desde_lineas` |
| `from contaperu.formato import Opciones` | `from contaperu.drivers.kit import Opciones` |
| `contaperu.cli`, `contaperu.servidor_mcp` | `contaperu.puertas.cli`, `contaperu.puertas.servidor_mcp`; los comandos no cambian |
| `comparar_sire.leer(ruta)` · `pcge.cargar_equivalencias(ruta)` | `comparar_sire.leer_bytes(datos)` · `pcge.cargar_equivalencias(datos)` |

No cambian de sitio ni avisan: `asiento.*`, `drivers.concar.filas_de_comprobante`, `igv.aplicar_igv`,
`igv.aplicar_total`, `detracciones.normalizar`, `detracciones.monto_detraccion`, `validar.marcar_duplicados`,
`validar.revisar` y `modelo.clave_de`. El `resumen` de cada exportación conserva sus claves.

Lo que sí cambia de comportamiento está arriba en negrita. Lo que no se aplicó y queda por decidir: descartar al
exportar las detracciones que la tabla del contribuyente no reconoce (movería de sub-diario una factura y cambiaría el
Excel de CONCAR validado), e igualar el serie-número de `diagnosticar` al de la línea.

## [0.10.0] — 2026-09-13

**CONTASIS entra como driver de serie**, con lo que hizo falta para que un segundo sistema contable salga del mismo
documento que CONCAR. CONTASIS importa su registro de compras y de ventas —una fila por comprobante, con la cuenta
de la base y la del total— y arma el asiento él mismo: cada columna sale de la misma función del núcleo que usa el
asiento de CONCAR, y ningún driver decide una cuenta.

**El documento lleva los hechos; las cuentas llegan aparte.** Decisión de John (12-sep-2026) al integrar CONTASIS:
el JSON universal `open-accounting` es el riel que recibe cualquier input, y las cuentas contables viven en la
aplicación —en la configuración de cada entorno y en lo que el contador decide en su Revisión—. El motor recibe
tres piezas: el documento, la imputación de cada documento y la configuración. **El Excel de CONCAR no cambia**:
los casos de `tests/test_snapshot_concar.py` salen idénticos celda a celda. El estándar pasa a la `0.3` y se llama
`open-accounting`.

**La configuración se declara, va por secciones y la valida el motor.** Decisión de John (13-sep-2026): el dato se
guarda una vez, la contabilidad general también, y lo propio de cada sistema contable —sus códigos y en qué columnas
de su archivo va cada dato— vive en su sección: `{"cuentas": …, "concar": {"tipos": …, "columnas": …}, "contasis":
{"medio_pago": …}}`. El motor es de cualquier aplicación que se construya encima: cada driver declara lo que se
configura en su sección, el motor lo valida antes de generar y se lo describe a quien pinte la pantalla.

### Añadido
- **El driver `contasis`** (`drivers/contasis/`): el Excel de «FORMATO REGISTRO DE COMPRAS» y «FORMATO REGISTRO DE
  VENTAS» del Sistema Experto Contable 26.00 (NewContaSis), con sus 50 y 44 columnas transcritas de la plantilla
  oficial, sin sus filas de notas y con su pestaña. Las reglas de formato las revisó John contra un registro que
  CONTASIS importó (12-sep-2026):
  - textos rellenos con espacios hasta su largo, la serie tal como la trae el comprobante y el número sin ceros a
    la izquierda;
  - importes en soles: en dólares, cada columna × T.C. y el total en «equivalente en dólares»;
  - la nota de crédito en negativo, el % IGV legal y la glosa cortada a 60;
  - la boleta de compras, entera en no gravadas, y la detracción vacía;
  - el recibo por honorarios queda fuera del archivo (`EXCLUYE_TIPOS`);
  - una cuenta por documento (`cuenta_unica`), el medio de pago del entorno y las cuentas de otros tributos e ICBPER,
    que se configuran como el resto: su sección declara `medio_pago` (`001`), y lo general, `cuentas.otros_tributos` y
    `cuentas.icbper` (vacías);
  - el centro de costo también en su segunda columna de centro de costos, si su sección la elige (`columnas`);
  - anchos de columna para que el archivo se lea al abrirlo: los de la plantilla, los que ensanchó John al revisar
    el primer archivo generado, y ninguna fecha por debajo de lo que la deja ver.

  Lo que no cabe —otra moneda, dólares sin T.C., un rango de boletas, IVAP, un código más largo que su columna— lo
  dice `no_caben`. `tests/test_snapshot_contasis.py` congela las filas celda a celda, y
  `tests/test_plantilla_contasis.py` compara columnas y celdas con la plantilla y el registro validado cuando están
  en `tests/fixtures/privado/contasis/` (fuera de Git).

  Su formato es `contasis_xlsx`, en compras y en ventas (`FORMATOS`). **Aceptado el 13-sep-2026:** CONTASIS importó
  los dos Excel que genera el driver, el registro de compras y el de ventas de un mes real, con los anchos ya
  fijados. Los del 12-sep-2026 eran registros que CONTASIS ya había importado; estos los generó el driver.
- **`condicion_pago`** (`contado` | `credito`) en el comprobante: lo que declara el documento sobre su pago. En la
  factura electrónica es obligatorio (`PaymentTerms FormaPago`), y el lector de XML ya lo leía y lo dejaba en
  `datos_raw.forma_pago`; ahora es campo, y una factura con cuotas es a crédito. Vacío no es contado: es que el
  documento no lo dice. «Crédito» o «CONTADO» se normalizan; otro valor se rechaza.
- **`id_externo`** en el comprobante (era un nombre reservado): el id con el que la aplicación conoce el
  documento, y la llave de su imputación.
- **La imputación** (`asiento.Imputacion`): la cuenta, el centro de costo, la cuenta del total y el **reparto** de
  un documento, que llegan aparte y por `id_externo`: en la fachada, el argumento `imputacion` de `exportar`,
  `diagnosticar` y `generar_asiento`. En la configuración guardada, `imputaciones` es un error; la fachada se la
  entrega al núcleo dentro de la configuración aplicada (`operaciones.con_imputacion`). El
  reparto divide solo la base —el caso: una factura con una parte de sistemas y otra de
  desarrollo; la plantilla de CONTASIS admite varias filas por documento—, y el asiento lleva una línea de gasto o
  ingreso por parte. Un reparto con cuenta o centro al lado, o la imputación de un `id_externo` que no está, se
  rechazan en la puerta.
- **`reparto_que_no_cuadra`** (en `diagnosticar` y `faltantes_para`) y **`asiento.RepartoNoCuadra`**: las partes
  suman la base del asiento, sin tolerancia; si no, el mes no está listo y `lineas_del_comprobante` no arma ese
  asiento.
- **`asiento.partes_de` y `asiento.cuenta_tercero`**: resuelven la cuenta de la base y la del total una sola vez
  para todos los drivers. La del total vivía dentro de `lineas_del_comprobante`; se sacó primero sin cambiar nada.
- **`igv.base_imputable` e `igv.igv_del_asiento`**: la regla de que en compras la boleta y el recibo por
  honorarios no dan crédito fiscal salió de `lineas_del_comprobante`, porque la comprobación del reparto la necesita
  igual.
- `estandar/LEEME.md`: **documento, imputación y configuración**, con la forma de la imputación, y **las dos
  familias de salida** (registro y asiento). Y los nombres reservados que pide CONTASIS: `medio_pago`,
  `retencion_igv`, `percepcion` y `no_domiciliado`.
- **La familia registro en el contrato de drivers: la forma `desde_comprobantes(libro, comprobantes, config,
  opciones)`**, para un sistema contable que importa su registro de compras o de ventas y arma el asiento él mismo
  (CONTASIS). El driver recibe los comprobantes y la configuración, con la imputación dentro,
  y lee cada cuenta de `asiento.partes_de` y `asiento.cuenta_tercero`: no decide ninguna. El núcleo no le arma
  asiento ni le numera nada, y le exige la cuenta antes de llamarlo (`contrato.EXIGE_NUCLEO_REGISTRO`); puede
  exigir además el centro de costo (`EXIGE_POSIBLES_REGISTRO`). La equivalencia del tipo y el código de la
  moneda son de la configuración del asiento y no le aplican. `diagnosticar` le cuenta la cuenta, el reparto y
  el centro, sin sub-diarios.
- **`contrato.familia(modulo)`** (`registro` | `asiento`) y **`contrato.lleva_cuentas(modulo)`**: la configuración
  la pide todo driver que lleva cuentas; los correlativos, solo el que arma asientos (`arma_asientos`). El recurso `contaperu://drivers` del MCP dice la familia de cada driver.
- **`igv.por_destino`**: la base y el IGV de una compra en las tres parejas del destino de la adquisición (DG,
  DGNG, DNG). Vivía dentro de `formato.columnas_igv_compras`, la del SIRE, y la plantilla de importación de
  CONTASIS lleva las mismas seis columnas (J–O): la regla no puede vivir dos veces. El TXT del SIRE no cambia.
- **La imputación entra por las dos puertas**: `--imputacion` en `contaperu desde-json` y en `contaperu
  diagnosticar`, y el argumento `imputacion` en las herramientas `generar_asiento`, `diagnosticar` y `exportar`
  del MCP. `operaciones.con_imputacion` es pública: la CLI escribe bytes y llama al núcleo sin pasar por
  `exportar`.
- **`igv.tasa_legal`**: la tasa legal del IGV que cuadra con la base y el IGV (la general o una reducida del
  catálogo), con la tolerancia de `validar`; si ninguna cuadra, la del cociente a 2 decimales. Es la que pide un
  registro («Porcentaje I.G.V. — Ejemplo: 18.00», plantilla de CONTASIS): el registro que CONTASIS validó escribe
  18 aunque base e IGV, redondeados ítem a ítem, den 17.98. `igv.tasa_calculada` no cambia, ni la tasa entera de CONCAR.
- **`cuenta_unica`**, un requisito que puede declarar un driver de registro: su destino lleva una cuenta por
  documento y no admite un reparto de la base (CONTASIS arma un asiento por fila, John 12-sep-2026).
  `diagnosticar` lo dice como `reparto_no_admitido` —a quién pedirlo: al contador— y el núcleo se niega con
  `asiento.RepartoNoAdmitido`. A quien no lo declara no le aparece.
- **`no_caben(libro, comprobantes, config)`**, opcional en el contrato de drivers: lo que un formato no puede
  llevar aunque la contabilidad esté completa (una moneda que no tiene, un código más largo que su columna).
  `diagnosticar` lo lista en `faltantes.no_cabe`, por motivo, y deja el mes «no listo»; el núcleo se niega con
  `drivers.contrato.NoCabe` antes de llamar a un driver `desde_comprobantes`, y la CLI lo dice sin traceback.
- **`asiento.FALTAS`**, la única tabla de lo que impide exportar (clave, requisito, excepción, texto, a quién pedirla
  y título de la CLI), y **`asiento.NoExportable`**, la base de sus excepciones y de `contrato.NoCabe` y
  `concar.CorrelativoDesborda`: quien exporta atrapa una sola y lee su `clave`, la de su fila de `FALTAS` o la propia
  de un driver (`CorrelativoDesborda` lleva `sub_diario_desborda`: un sub-diario que pasaría de 9999).
  **`asiento.correlativos_de_partida`**, el correlativo de partida de cada sub-diario. Y en `modelo`, **`CENTIMO`**,
  **`a_decimal`**, **`texto_tasa`** y **`serie_y_numero`**: cada uno es la única copia de lo que se repetía.
- **La configuración declarada** (`contaperu/configuracion.py`): `Campo` (clave, tipo, valor por defecto, patrón,
  título, ayuda) y `Columna` (en qué columna de un archivo puede ir un dato, con su letra en compras y ventas, fija o
  marcada), con `validar`, `por_defecto`, `describir` y `ConfiguracionInvalida`, que trae todos los errores con su
  ruta. Se declara en tres sitios: lo general en `CONFIGURACION_GENERAL`, lo que lee el asiento en
  `asiento.CONFIGURACION_DEL_ASIENTO` y lo propio de cada sistema en su driver (`CONFIGURACION` y
  `COLUMNAS_ELEGIBLES`). El contrato gana `configuracion`, `columnas_elegibles`, `seccion_por_defecto`, `describir`,
  `centro_en_anexo` y `DATOS_CON_COLUMNAS`, e `incumplimientos` examina lo declarado.
- **`columnas`: en qué columnas va el centro de costo**, elegidas en la sección de cada sistema. En CONCAR, la M,
  fija; la X de la línea del gasto como referencia, y la X del tercero, marcada de fábrica. En CONTASIS, su columna de
  centro de costos, fija, y la segunda. Una aplicación guarda el centro una vez y elige dónde sale.
- **En la fachada:** `operaciones.errores_de_configuracion`, `configuracion_por_defecto` (la forma guardada, con los
  valores por defecto de cada sección) y `describir_configuracion` (lo que se configura, para pintar una pantalla).
  `diagnosticar` dice `errores_de_configuracion` y el motivo `configuracion_invalida` en vez de lanzar, y
  `generar_asiento` recibe `driver`.
- **En las puertas:** el recurso `contaperu://configuracion` y la clave `configurable` en `contaperu://drivers` del
  MCP, el `driver` de su `generar_asiento`, y `contaperu configuracion [--driver] [--por-defecto]` en la CLI.
- **Los vigilantes de la configuración:** una configuración espía comprueba, por driver, que lo que se lee está
  declarado y lo declarado se lee; dos pruebas leen el código para que ni un driver ni el núcleo pidan por su nombre
  una clave que no les toca; y `test_frontera` comprueba que el motor no nombra ninguna aplicación.

### Cambiado (rompe)
Sin alias ni compatibilidad hacia atrás (John, 12-sep-2026: era el momento de rebajar la deuda de nombres, con la
arquitectura recién cambiada y contab-core sin usuarios activos, que se ajusta a la vez). Los tres snapshots
—el Excel de CONCAR, el registro de CONTASIS y las líneas neutrales— no cambian ni una celda, y julio rehecho desde
los registros que CONTASIS importó sale igual que antes de los renombres. Con la configuración por secciones
(13-sep-2026) solo cambió la entrada de un caso: el área de la detracción de `detraccion_area_y_tipo_doc` era `9001`, y
la sección de CONCAR rechaza un área de más de sus 3 caracteres.

- **La configuración va por secciones y se valida entera**: lo general en la raíz y lo de cada sistema en su sección.
  Una clave de un sistema en la raíz —la forma plana de antes—, una retirada o una desconocida detienen la generación
  con `ConfiguracionInvalida` y un mensaje que dice adónde va (`CLAVES_RETIRADAS`). `generar` también la comprueba,
  para quien lo llama directamente.
- **La tabla de detracciones que se reconocen** son las claves de `detraccion_tasas`, que es general (`null`: se
  reconoce sin tasa); `detraccion_codigos` queda para el código interno de CONCAR.

- **El estándar se llama `open-accounting`** (antes `pe-ledger`) y pasa a la `0.3`: la clave del documento es
  `open_accounting`, el esquema `estandar/open-accounting.schema.json`, la constante `OPEN_ACCOUNTING` y el recurso
  del MCP `contaperu://estandar/open-accounting`. `datos_raw` pasa a `datos_originales`. Rompe a quien lea los
  nombres viejos; contab-core se ajusta a la vez.
- **CONCAR sale del núcleo**, con el mismo reparto que CONTASIS (`drivers/concar/datos.py`, `proyeccion.py` y
  `xlsx.py`): el núcleo ya no importa ningún driver.
- `contrato.incumplimientos` explica de otra manera por qué un driver de la forma `linea` no declara `EXIGE`
  («no lleva cuentas»): ya no es cosa solo de los de asientos, porque uno de registro también lo declara.

Los nombres del núcleo:

| Antes | Después |
|---|---|
| `asiento/datos.py`, `DEFAULTS` | lo general en `contaperu/configuracion.py` (`CONFIG_POR_DEFECTO`, sin lo de ningún sistema), lo del asiento en `asiento/configuracion.py` (`CONFIGURACION_DEL_ASIENTO`) y lo de cada sistema en su driver; los datos del Excel, en `drivers/concar/datos.py` |
| `EXCEL_HEADERS` (`row1`, `row2`, `row3`), `FLAG_CONVERSION` | `drivers.concar.datos.CABECERAS` (`titulos`, `notas`, `formatos`), `MARCA_CONVERSION` |
| `asiento.asiento`, `asiento.tasa_igv`, `asiento.nombre`, `asiento.CorrelativoDesborda` | `drivers.concar.filas_de_comprobante`, `tasa_igv_entera`, `nombre`, `CorrelativoDesborda` |
| `asiento.desde_fila`, `asiento.a_lineas`, `ETIQUETAS_SUB_DIARIO` | `drivers.concar.desde_fila` y `a_lineas`; la tabla sin uso, fuera (queda `etiquetas_sub_diario`) |
| la configuración bajo la clave `concar`; `tipos.NN.concar`, `cc_referencia_en_x`, `cc_en_anexo_auxiliar` | lo general en la raíz y lo de cada sistema en su sección; `concar.tipos.NN.sigla`; el centro en la X, con las columnas `anexo_auxiliar` y `anexo_auxiliar_del_tercero` de `concar.columnas.centro_costo` |
| `tipo_concar`, `_mapa` | `sigla_documento`, `equivalencia_tipo` |
| `asiento/construir.py` | `asiento/resolucion.py` |
| `merge_config`, `resolve_cxp_account`, `resolve_cxp_detraccion_account` | `fundir_config`, `cuenta_por_pagar`, `cuenta_por_pagar_detraccion` |
| `build_xlsx`, `DRIVER_DEFAULT` | `escribir_xlsx`, `DRIVER_POR_DEFECTO` |
| `fmt_fecha`, `fmt_monto`, `fmt_tc`, `fmt_numero` | `formatear_fecha`, `formatear_monto`, `formatear_cambio`, `formatear_numero` |
| `filas_sin_cuenta`, `filas_sin_centro`, `tipos_sin_mapa` | `comprobantes_sin_cuenta`, `comprobantes_sin_centro`, `tipos_sin_sigla` |
| `cuenta_gasto`, `cuenta_venta`, `cuenta_de_fila` | fuera: la cuenta de la base la resuelve `partes_de` |
| `asiento_neutral(c, contab, mes, numero_comprobante, op, venta)`, `mes_del_libro` | `lineas_del_comprobante(c, config, limites, correlativo, opciones, es_venta)`, `limites_del_periodo` |
| `contrato.necesita_config`, `necesita_asiento`, `EXIGE_POSIBLES`, `EXIGE_NUCLEO` | `lleva_cuentas`, `arma_asientos`, `EXIGE_POSIBLES_ASIENTO`, `EXIGE_NUCLEO_ASIENTO` |
| `DriverTexto`, `DriverRegistro`, `DriverArchivo`, `DriverAsientos` | `DriverRegistroTexto`, `DriverRegistroArchivo`, `DriverAsientoComprobantes`, `DriverAsientoLineas` |
| `generar(…, **params)` con `contab`; `generar.lineas` | `generar(…, config=…, correlativos=…)`; `lineas_de_texto` |
| `Exportado.txt`, `.zip`, `.nombre_zip`, `.n_filas` | `.texto`, `.comprimido`, `.nombre_comprimido`, `.comprobantes` |
| `igv.tasa`, `detracciones.monto`, `detracciones.tasa`, `drivers.formato` | `tasa_calculada`, `monto_detraccion`, `tasa_detraccion`, `formato_de` |
| `asiento.config_de(config_cliente, config_cuenta)` con sus tres capas; `operaciones.configuracion`, que aceptaba la forma anidada | `operaciones.config_aplicada(configuracion, driver)`: lo general con sus valores por defecto y encima la sección del destino con los suyos, plana; validada entera |
| los parámetros `contab` y `conf`, `op`, `mod`, `venta` | `config`, `opciones`, `modulo`, `es_venta` |
| `xml_ubl.parsear(data, tipo_libro)` | `parsear(datos, libro)`, como el lector del SIRE |
| `lectores.archivos.Resultado`, `partida_doble.Resultado`, `pcge.cargar`, `pcge.catalogo.cargar` | `ResultadoLectura`, `Cuadre`, `cargar_equivalencias`, `cargar_catalogo` |
| `asiento.REQUISITO_DE`, `operaciones.TEXTO_FALTANTE` | `asiento.FALTAS` (y `asiento.FALTA`, por clave) |
| `TipoSinMapa`, `CorrelativoFaltante`, `MonedaSinCodigo` | `SinSigla`, `SinCorrelativo`, `SinCodigoDeMoneda` |
| `RepartoNoCuadra` y `RepartoNoAdmitido` heredan de `SinCuenta` | todas las excepciones de exportar heredan de `NoExportable` |
| `asiento.D2` | `modelo.CENTIMO` |
| `lineas_del_comprobante` y `lineas_del_libro` leían `centro_como_referencia` y `centro_en_anexo_del_tercero` | el parámetro `centro_en_anexo` (`principal`, `tercero`), que calcula `contrato.centro_en_anexo` desde las columnas elegidas |
| el parámetro `config` de `exportar`, `diagnosticar`, `generar_asiento` y `revisar` | `configuracion`, la forma guardada (`config` queda para la aplicada) |

Las respuestas de la fachada, el MCP y la CLI (las herramientas, sus parámetros y las opciones no cambian):

| Antes | Después |
|---|---|
| `faltantes`: `sin_centro_de_costo`, `tipos_sin_equivalencia`, `monedas_sin_codigo`, `sub_diarios_sin_correlativo`, `reparto_no_cuadra`, `no_caben` | con `sin_*`, como el modal de contab-core: `sin_centro`, `sin_sigla`, `sin_codigo_de_moneda`, `sin_correlativo`, `reparto_que_no_cuadra`, `no_cabe` (también en `que_falta[].motivo`) |
| `exportar.filas` | `exportar.comprobantes` |
| `fuera_del_registro`, en el resumen y en `diagnosticar.totales` | `fuera_del_destino` |
| `con_avisos`, `con_errores` en el resumen | `con_aviso`, `con_error`, como en `diagnosticar` |
| `_revision.total`, `_revision.bloquean_la_exportacion` | `_revision.comprobantes`, `_revision.bloqueantes` |
| el resumen de CONCAR `filas_excel`; por sub-diario `n`, `desde_cod`, `hasta_cod` | `filas`; `comprobantes`, `desde_codigo`, `hasta_codigo` |
| la herramienta `configuracion_por_defecto` devolvía la configuración plana | la forma por secciones, que se puede volver a pasar |

`por_que_no` y la lista de la CLI siguen el orden de `asiento.FALTAS`: sigla, código de moneda, reparto no admitido,
cuenta, reparto que no cuadra y centro.

### Retirado
- `Opciones.correlativo` (el campo 3 del PLE), `formato.fmt_fecha_libre` y `drivers.csv.construir`, que además se
  saltaba los requisitos del destino: no los usaba nadie.
- `asiento.config_aplicada` (queda `operaciones.config_aplicada`, que conoce los drivers) y, en la configuración,
  `centro_como_referencia` y `centro_en_anexo_del_tercero`: los reemplazan las columnas del centro de CONCAR.
- **`cuenta_contable` y `centro_costo` salen del comprobante** (`open-accounting 0.3`): la cuenta y el centro de cada
  documento llegan solo en la imputación, y un documento que todavía los trae se rechaza en vez de perderlos en
  silencio. En esta rama hubo antes un `cuenta_tercero` y unas `imputaciones` dentro del comprobante: nunca se
  publicaron, y salieron al separar la imputación del documento.

## [0.9.0] — 2026-09-12

Una regla que estaba sin fuente, corregida contra la norma: **un comprobante de compras del mes anterior no
es una observación**. John lo vio en pantalla (un recibo de luz del 29/08 pintado de ámbar dentro del mes 09)
y la Ley 29215, art. 2, dice que la compra se anota en el mes de emisión **o en los 12 siguientes**.

### Cambiado
- **En compras, el comprobante emitido en un mes anterior ya no produce observación** mientras esté dentro
  del plazo de anotación (Ley 29215, art. 2, texto del D.Leg. 1116: «el mes de su emisión o del pago del
  Impuesto, según sea el caso, o … los 12 (doce) meses siguientes»). Hasta ahora `PERIODO_ANTERIOR` avisaba
  a cualquier fecha anterior —de un mes o de dos años— sin norma detrás, y como todo aviso convertía la fila
  en «observada». Es un **cambio de comportamiento**: las filas que hoy salen observadas solo por eso pasan a
  «ok» al revalidar. En un documento aduanero la referencia es la fecha de pago del impuesto (campo 6 del
  RCE): el «o del pago del Impuesto» del artículo.
- **En ventas el aviso `PERIODO_ANTERIOR` se queda** —ahí no hay plazo: el IGV nace con la emisión (Ley del
  IGV, art. 4)— y su texto ahora lo dice así. Deja de hablar del Excel de CONCAR: eso ya lo dice el resumen
  de la exportación («extemporáneos al 01/MM»).

### Añadido
- **`CREDITO_FISCAL_FUERA_DE_PLAZO`** (aviso, no bloquea): la compra emitida hace más de 12 meses. Dice el
  hecho —fuera del plazo de anotación— y deja la decisión sobre el crédito fiscal al contador. Está en
  `PEDIR_A` (contador).
- `validar.PLAZO_ANOTACION_MESES = 12`, con la nota de relevo: el **D.Leg. 1669** (28-sep-2024) lo baja a 0
  meses para los electrónicos, 2 para los físicos y 3 con detracción, pero rige recién con la Resolución de
  Superintendencia que SUNAT no ha publicado (verificado el 12-sep-2026), y lo emitido antes de esa vigencia
  conserva los 12. Ese día cambia la constante y entra la distinción por `origen` y `detraccion`, con su cita.

## [0.8.0] — 2026-09-11

Lo que `REFERENCIAS.md` proponía y tenía un caso real detrás (decisión de John, 11-sep-2026): el
destino declara qué exige, cada exportación deja su huella, y `diagnosticar` dice a quién pedir lo que
falta. **El Excel de CONCAR validado no cambia**: los 42 casos de `tests/test_snapshot_concar.py` siguen
idénticos celda a celda.

### Cambiado
- **El driver de CONCAR se detiene sin centro de costo** donde la cuenta lo lleva (`SinCentro`) y cuando
  un sub-diario pasaría de 9999 (`CorrelativoDesborda`). Las dos reglas existían —la del contador del
  06-sep-2026 y la de los cuatro dígitos de CONCAR— pero las aplicaba solo el portal antes de llamar al
  motor; el driver generaba igual. Es un **cambio de comportamiento** para quien use el motor sin el
  portal: un mes que antes salía con la M vacía ahora se niega y dice cuáles. Lo declara `EXIGE`.
- **`diagnosticar` decide «listo» por lo que exige el destino** (`exige` en la respuesta): el CSV no
  bloquea por centro ni por moneda; CONCAR sí. `faltantes` conserva sus cinco claves, informando.
- La CLI remite a `contaperu diagnosticar` también ante `SinCentro` y `CorrelativoDesborda`.

### Añadido
- **`EXIGE` en el contrato de driver** (`drivers/contrato.py`): lo que ese ERP no puede importar sin y
  que el núcleo, si no se lo dicen, deja pasar (`centro_costo`, `moneda`). La cuenta y la equivalencia
  del tipo las exige el núcleo a todo driver de asientos. `contrato.exige(mod)` devuelve la unión;
  `incumplimientos()` rechaza un requisito fuera del catálogo y un `EXIGE` en un driver de texto. El
  recurso MCP `contaperu://drivers` lo publica.
- `asiento.faltantes_para()` y `asiento.exigir_requisitos()`: una sola lista de comprobaciones para el
  driver (que lanza), el núcleo (`generar._desde_lineas`, para los drivers `desde_lineas`) y
  `diagnosticar` (que describe).
- **La huella del asiento** (`asiento/huella.py`): sha256 del contenido de las líneas neutrales, en su
  orden y sin el correlativo. Va en `resumen["huella"]` de todo driver de asientos, en `_asiento.huella`
  de `generar_asiento` y en **`_exportacion`** de `exportar` (`{driver, archivo, huella, fecha}`). La
  misma tanda exportada otra vez —tras un «deshacer»— lleva la misma huella: es lo que permite avisar
  de que ese contenido ya salió, porque el Excel de CONCAR se **suma** al importarlo dos veces. La
  `fecha` la pone quien llama (`exportar(..., fecha="AAAA-MM-DD")`, también en el MCP); el núcleo no
  mira el reloj. La fórmula es contrato y `tests/test_huella.py` la fija con un valor literal.
- **`que_falta` y `pedir_a` en `diagnosticar`**: lo que bloquea para ese destino, agrupado por motivo,
  con a quién pedírselo —`contador` si se resuelve mirando el documento o el plan de cuentas,
  `sistema` si es configuración del destino o un dato público que no está en el papel—. La tabla
  (`operaciones.PEDIR_A`) cubre todos los códigos de `validar.py` y un test lo comprueba recorriendo el
  módulo. `proveedor` queda reservado. La CLI lo imprime.
- **`REFERENCIAS.md`**: cómo modelan el asiento, los impuestos, las dimensiones, la escritura y la
  idempotencia la API de QuickBooks Online, la de Xero y las APIs unificadas de EE. UU. (Merge, Codat,
  Rutter, Apideck), comparado campo a campo con `pe-ledger`; qué no se toma y por qué; y la propuesta
  de campos opcionales de la que sale esta versión. `id_externo`, `dimensiones` y `estado` de la línea
  quedan como **nombres reservados** (`estandar/LEEME.md`) hasta que haya un caso real.

### Corregido
- `README.md` y `estandar/LEEME.md` decían pe-ledger 0.1; es 0.2 desde la 0.6.0. Y el docstring de
  `test_frontera` decía que el portal instala solo `[excel]`: instala también `[mcp]` desde que monta su
  conector.

## [0.7.0] — 2026-09-11

Infraestructura para escalar: el núcleo deja de estar atado al formato de un ERP, un driver nuevo se
enchufa sin tocar el repositorio, y un agente puede preguntar qué falta antes de exportar. **Ninguna
regla contable cambia**: el Excel de CONCAR sale idéntico celda a celda (lo prueba un snapshot de 42
casos congelado antes del refactor).

### Cambiado
- **El asiento nace en líneas neutrales; CONCAR pasa a ser una proyección.** La lógica contable sale
  de `asiento.construir.asiento()` a `asiento/motor.py` (`asiento_neutral`, `lineas_del_libro`), que
  arma las líneas de `pe-ledger` directamente; el Excel se proyecta desde ellas en
  `drivers/concar/proyeccion.py`. Hasta ahora la línea «neutral» se sacaba releyendo las columnas de
  CONCAR y heredaba su vocabulario. `asiento()` conserva su firma y su salida: es API pública.
- **La línea neutral dice más**: `rol` (`principal`, `igv`, `retencion_4ta`, `tercero`,
  `detraccion_tercero`, `detraccion`), `documento.tipo_cp` y `referencia.tipo_cp` (el código SUNAT,
  al lado de la sigla del ERP), `detraccion.codigo`, la glosa **entera** (el corte a 40/30 es de
  CONCAR) y `tasa_igv` como texto exacto (`"10.5"`; redondear es cosa del ERP). Son campos opcionales
  añadidos: el estándar sigue en `pe-ledger` 0.2.
- **El registro de drivers carga los de terceros** por entry points (grupo `contaperu.drivers`). Los de
  serie ganan ante un nombre repetido; uno que no cumple el contrato o revienta al importarse se ignora
  con un `AvisoDriver` en vez de tumbar el registro. `drivers.DRIVERS` se muta en sitio, así que quien
  ya lo importó ve lo mismo; `drivers.recargar()` vuelve a buscar.
- **El driver CSV pasa a la forma `desde_lineas`** y sirve de plantilla; conserva `construir` por
  compatibilidad.
- **La CLI llega a todos los drivers.** `desde-json --driver csv|concar` reventaba con un `TypeError`
  porque nunca pasaba la configuración ni los correlativos (venía así desde antes); ahora entran por
  `--config` y los correlativos arrancan en 1, como en `operaciones.exportar`. Lo que falte se dice y
  remite a `contaperu diagnosticar`. Los JSON de entrada se leen con `utf-8-sig`: el Bloc de notas y
  `Out-File` de PowerShell escriben BOM.

### Añadido
- **`operaciones.diagnosticar`**, herramienta MCP `diagnosticar` y comando `contaperu diagnosticar`:
  en una sola respuesta, si el mes está listo y por qué no, bloqueantes y avisos por serie-número, qué
  falta para el destino (cuenta, centro de costo, tipos sin equivalencia, monedas, sub-diarios sin
  correlativo), detracciones sin constancia, resumen por contraparte y desde qué correlativo arranca
  cada sub-diario. No añade reglas: reúne comprobaciones que ya existían y las describe en vez de
  lanzarlas. Deja fijado que el centro de costo lo **avisa** el diagnóstico pero el driver de CONCAR
  sigue sin pararlo: cambiar eso es una decisión aparte.
- **`drivers/contrato.py`**: las tres formas de driver (`linea`, `construir` y la nueva
  `desde_lineas`, que solo ve líneas neutrales ya numeradas y cuadradas), `incumplimientos()` para
  decir qué le falta a uno, y `tests/test_contrato_drivers.py`, el examen que pasa cualquier driver
  registrado.
- **`tests/test_snapshot_concar.py`**: 42 casos con las 41 columnas del Excel congeladas celda a celda
  (y las líneas neutrales aparte). Regenerarlo es una decisión contable con fuente, no un trámite.
- **`ARQUITECTURA.md`**: los tres niveles, el flujo comprobante → línea neutral → proyección, núcleo /
  fachada / puertas, cómo se enchufa un driver y lo que no se negocia.

### Corregido
- El README decía nueve herramientas y tres recursos en el MCP; eran diez y cuatro (faltaban
  `buscar_cuenta_pcge` y el catálogo del PCGE 2026). Ahora son once y cuatro.

## [0.6.0] — 2026-09-11

### Cambiado
- **La base y el IGV son siempre netos; los descuentos ya no entran en el total** (estándar `pe-ledger` 0.2).
  `dscto_base`/`dscto_igv` pasan a decir qué parte de la base y del IGV informa el SIRE en sus campos 16 y 18.
  Una nota de crédito de descuento global —la FC01-45 del contraste de agosto— llegaba distinta por cada
  puerta, y las dos se bloqueaban con `TOTAL_NO_CUADRA`: del XML, con la base **y** el descuento, y el TXT del
  SIRE la contaba dos veces; de la propuesta de SUNAT, con base e IGV en cero, así que el asiento de CONCAR
  perdía la línea del IGV y el portal la pintaba «Inafecto». Ahora las dos dan base 9985.36, IGV 1797.36 y el
  descuento igual, validan, y el TXT la escribe como SUNAT (15 = 0.00, 16 = −9985.36).
- El TXT del SIRE escribe el campo 15 como `signo · base + descuento` (y el 17 igual): el total es la suma con
  signo de los campos, como en la exportación real de SUNAT. El lector de la propuesta hace lo inverso, y
  rechaza un descuento en positivo.
- El lector XML solo llena el descuento en una NC de ventas cuyo descuento de documento es todo su importe;
  en facturas, notas de débito y compras queda en cero, porque la base del XML ya es neta. Cada descuento de
  documento queda anotado en `datos_raw["descuentos_globales"]`.
- `igv.aplicar_igv` devuelve también los dos descuentos: una nota entera como descuento sigue entera.

### Añadido
- `igv.aplicar_total()`: el total que dice el papel sin tocar el IGV; lo absorbe el importe principal (la
  regla de la celda «Total» del portal, que hasta hoy calculaba el navegador).
- Error `DSCTO_MAYOR_QUE_BASE`.

## [0.5.0] — 2026-09-10

### Cambiado
- **El monto de la detracción tiene una sola cifra: la del motor.** El cálculo que vivía privado en el
  asiento (total × tasa en soles enteros, con el T.C. si es en dólares) es ahora `detracciones.monto()`, y
  lo usan el asiento y `detracciones.normalizar()`, que desde hoy anota en cada detracción su `monto` y la
  tasa de la tabla para ese código (`tasa_tabla`). Hasta ahora el portal enseñaba otra cifra —calculada en
  el navegador con decimales, o la que la IA leyó del PDF— que no siempre era la que iba a CONCAR.
  `normalizar()` no toca la tasa del comprobante: la huella del asiento depende de ella.

### Añadido
- `detracciones.monto()`, `detracciones.tasa()` y `detracciones.tasa_de_tabla()`.
- **Aviso `DETRACCION_TASA_DISTINTA`** cuando la tasa con la que va a salir la detracción no es la de la
  tabla del contribuyente para ese código: el caso de una IA que lee un 10 % en un código del 12 %. Aviso
  y no error, porque la del comprobante puede ser legítima.

## [0.4.0] — 2026-09-10

### Cambiado
- **La tasa del IGV ya no se supone en ninguna parte: sale de cada comprobante** (decisión de John,
  10-sep-2026: puede ser 18, 10.5 o 0). `asiento.tasa_igv()` —la columna AO del Excel de CONCAR— es
  ahora la tasa del comprobante (IGV ÷ base) redondeada a entero, porque CONCAR solo admite enteros.
  Desaparecen el **18 de respaldo** para un IGV sin base (ese comprobante no llega al asiento: la
  validación lo para con `IGV_NO_CUADRA`) y la regla que llevaba el **10.5 al 10**; las dos suponían
  una tasa en vez de leerla. Sale también `tasa_igv` de `asiento.DEFAULTS`. **Cambio de
  comportamiento:** un comprobante al 10.5 % sale ahora con AO = 11, no 10 — y la plantilla describe
  la columna con «valores validos 0,10,18», así que hay que comprobarlo con la primera importación real
  que lo traiga. Hoy no hay ninguno en producción: los 99 comprobantes con IGV están al 18 %.

### Añadido
- **`contaperu.igv`**: `tasa(igv, base)` y `aplicar_igv(comprobante, igv)`, el recálculo de importes
  cuando se escribe el IGV que trae el papel, sin tocar el total. Con IGV el comprobante es afecto y
  la base se deduce; sin IGV cae en inafecto. Lo consume el portal, que hasta ahora hacía esta cuenta
  en el navegador dividiendo entre 1.18.

### Corregido
- **La versión se escribía a mano en dos sitios y se separaron.** Llegaron a convivir **tres**:
  `0.3.0` en `pyproject.toml`, `0.2.0` en `contaperu/__init__.py` y `0.1.0` en la metadata de la
  instalación editable — y la del medio era la que el servidor MCP le decía a su cliente al
  presentarse, y la que imprimía `contaperu --version`. Ahora se escribe **una sola vez**, en
  `contaperu/_version.py`, y `pyproject.toml` la lee de ahí (`[tool.hatch.version]`). No al revés:
  leerla con `importlib.metadata` parece más limpio pero en una instalación editable esa metadata se
  congela el día que se instaló — así apareció el `0.1.0`. `PE_LEDGER` también estaba duplicado
  (`__init__.py` y `operaciones.py`) y ahora sale del mismo módulo.
- **La línea de comandos no pasaba por la fachada.** No importaba `operaciones` ni una vez:
  construía `Libro` y `Comprobante` por su cuenta y serializaba el documento a mano, así que emitía
  un JSON **sin la clave `pe_ledger`** mientras el servidor MCP sí la ponía — el mismo comprobante,
  dos documentos distintos según la puerta, hasta el punto de que un test tenía que añadir la clave
  para poder validar contra el esquema. Ahora las dos puertas leen y escriben por `operaciones`, y
  `desde-json` gana de paso lo que se saltaba: el motivo legible cuando falta el bloque `libro` y el
  tope de 5.000 comprobantes.

### Añadido
- **`tests/test_frontera.py`** — la frontera deja de sostenerse por convención. Comprueba que el
  núcleo no importa ninguna puerta ni el SDK del protocolo, que no sale a la red ni lee variables de
  entorno ni mira el reloj, que cada puerta pasa por la fachada, y que **las dos puertas producen el
  mismo documento para el mismo XML** (normalizando `archivo_nombre`, que es procedencia: el CLI
  recibe una ruta y el MCP bytes).
- **`tests/conftest.py`** — los tests corren **sin red de verdad**. Antes era un comentario en el
  YAML del CI; ahora un candado bloquea toda conexión que no sea a localhost y hay un test que
  comprueba que el candado muerde, con una IP y no con un nombre — con un nombre, la resolución DNS
  falla antes en una máquina sin red y el test pasaría en verde sin ejercitar nada.

### Cambiado
- **La línea de la detracción se calca de un Excel que CONCAR ACEPTÓ** (set-2026), no del borrador de
  la plantilla. El tipo de documento pasa de **`DT` a `DR`**: el `DT` anterior nunca llegó a
  importarse en un CONCAR de verdad. **Es un cambio de comportamiento** — quien ya exporte facturas
  con detracción verá `DR` donde antes veía `DT`—, y por eso la sigla queda además configurable
  (`detraccion_tipo_doc`): la Tabla General 06 la numera cada contribuyente.
- La misma línea estrena la **referencia al documento del que sale la detracción** (columnas Z, AA y
  AB: tipo, serie-número y fecha de emisión del comprobante). Es lo que traía el archivo validado, y
  solo la lleva esa línea: las otras cuatro del asiento siguen sin referencia. **En una nota de
  crédito o débito no se pisa la que ya había** —la del documento que la nota corrige—, porque no
  hay ningún archivo validado que diga que deba ser otra; queda pendiente de comprobar con una nota
  real.

### Añadido
- **`detraccion_area`**: el código de área (Tabla General 26 de CONCAR) de la línea de la detracción,
  columna V. Va **vacío de fábrica** a propósito: es un número propio de cada empresa, no una
  constante contable, y ponerle uno por defecto metería los apuntes de todo el mundo en un área que
  nadie eligió. **No se recorta a los 3 caracteres** que pide la plantilla: cortar `0612` a `061`
  mandaría el apunte a otra área en silencio, mientras que entero CONCAR lo rechaza y se ve. Es la
  diferencia con la glosa, que sí se corta — ahí sobra texto, aquí sobraría significado.
- **`detraccion_tipo_doc`**, la sigla de arriba, con `DR` de serie.
- **El catálogo oficial del PCGE 2026**: `contaperu/pcge/catalogo2026.json`, 1615 cuentas con su
  nombre y la **página impresa** de la norma que lo dice (77 madre · 311 de tres dígitos · 641 de
  cuatro · 586 de cinco). Es el dato que le faltaba al motor: sin él, quien registra una compra
  escribe `631101` y no hay nada contra lo que contrastarlo.
- `contaperu/pcge/catalogo.py` — `existe()`, `nombre_de()`, `buscar()` y **`resolver()`**. La regla
  que gobierna el módulo: **una cuenta que no está en el catálogo NO es un error**. El PCGE llega a
  cinco dígitos y cada empresa abre sus divisionarias debajo, así que `resolver()` devuelve la
  cuenta exacta o **su antecesora más larga** —de `603201` sale `6032 Suministros`—, que es
  información útil y no un rechazo. Medido contra un plan de cuentas real en producción: **137 de
  137 cuentas son de seis dígitos, ninguna existe literalmente en la norma y las 137 resuelven a su
  madre**. Un `existe()` que bloqueara habría bloqueado el plan entero.
- `herramientas/extraer_pcge2026.py`, que genera ese JSON desde el PDF oficial. El PDF **no entra
  al repositorio** (2 MB y no es nuestro); entra el extracto y el script con el que se hizo, para
  poder rehacerlo y auditarlo cuando salga una modificatoria.
- En el servidor MCP, el recurso **`contaperu://catalogos/pcge2026`** y la herramienta
  **`buscar_cuenta_pcge`** (por nombre o por código). Son **diez** herramientas ahora.

### Cambiado
- `adaptar_pcge2026` sigue con la tabla vacía, pero ahora dice **por qué**: este proyecto nace en
  2026 y trabaja con el PCGE 2026 desde el primer asiento, así que no hay plan anterior del que
  traducir. No es una tarea pendiente — es el riel para el día que una modificatoria sustituya
  cuentas, y ese día entrará como datos con su cita, no como código.

### Corregido
- Dentro de `contaperu.pcge` conviven **dos `cargar()`**: el de la tabla de adaptación, que devuelve
  `(mapeos, datos)`, y el del catálogo, que devuelve el diccionario de la norma. El servidor MCP
  llamaba al que no era y servía una lista donde el cliente esperaba un objeto — no reventaba,
  devolvía otra cosa. Ahora el submódulo `catalogo` se exporta con nombre propio y las llamadas se
  escriben `pcge.catalogo.…`; lo vigila el test que lee el recurso por el protocolo.

## [0.2.0] — 2026-09-10

**La primera versión pública.** La 0.1.0 existió pero nunca salió del disco: se instaló como wheel
local en el servidor de Global Procesos y no llegó ni a PyPI ni a un tag. Queda documentada abajo
porque ese wheel sigue corriendo en producción, y porque reutilizar su número para un código que se
comporta distinto es justo lo que SemVer sirve para evitar.

### Añadido
- **`cuentas_con_centro`** y **`cc_referencia_en_x`** en la configuración de CONCAR, y los helpers
  `lleva_centro()` y `cuenta_de_fila()`.
- `SECURITY.md`, `CODE_OF_CONDUCT.md`, este `CHANGELOG.md` y las plantillas de issue y de pull
  request.
- El esquema `pe-ledger` estrena **`$id` canónico**, colgado del tag del **estándar**
  (`pe-ledger-0.1`) y no del de la librería: quien lo cite no tiene por qué verlo cambiar cada vez
  que sale una versión del paquete.
- CI endurecido: acciones fijadas por SHA, permisos mínimos, CodeQL, Dependabot y publicación en
  PyPI por OIDC —sin ningún token guardado en el repositorio.
- Los tests de la regla del centro de costo: **152 en total**, sin red y sin credenciales, sobre
  Python 3.11, 3.12 y 3.13.

### Cambiado
- **El centro de costo lo decide la CUENTA, no un interruptor global.** Hasta ahora la columna M se
  rellenaba en toda línea principal con `usa_centros_costo` encendido, fuera cual fuera la cuenta. En
  CONCAR la marca «C. Costo habilitado» vive en cada cuenta del plan. El contador (09-sep-2026): «la
  cuenta 63 y 65 tiene habilitado el centro de costo en la columna M, pero cuando es una cuenta 60 por
  defecto no se debe asignar un centro de costo». Ahora `cuentas_con_centro` lo declara por prefijo,
  de fábrica `["63", "65", "70"]` — el `70` para que las ventas no cambien. Una cuenta fuera de la
  lista deja la M vacía y **deja de bloquear la exportación**: exigir un centro que no se escribe en
  ningún sitio obligaba a inventarlo.
- Y para esas cuentas, `cc_referencia_en_x` (apagado de fábrica) manda el centro a la **X de su propia
  línea** como referencia: «algunas empresas optan en colocar la columna X como referencia el centro de
  costo». Es independiente de `cc_en_anexo_auxiliar`, la X del tercero, que no cambia.
- `filas_sin_centro()` acepta `venta=False` como tercer parámetro opcional, igual que su hermana
  `filas_sin_cuenta()`: sin él, un libro de ventas resolvería la cuenta como si fuera de gasto.
- Los datos de los tests no dejan rastro de terceros: RUC, razones sociales y nombres son ficticios
  con dígito verificador correcto, siguiendo el patrón repetitivo del propio repositorio. Se conserva
  a propósito un RUC **inválido**, porque hay un caso que comprueba que el módulo 11 lo rechaza.

## 0.1.0 — 2026-09-09 (nunca publicada)

La primera versión que sirve para algo: lee un comprobante de SUNAT, arma la partida doble y la
exporta al formato que pide un sistema contable. Sin estado, sin base de datos y sin salir a la red.

### Añadido
- **El estándar `pe-ledger` 0.1**: la especificación escrita (`estandar/LEEME.md`) y su esquema
  formal (`estandar/pe-ledger.schema.json`, JSON Schema 2020-12), validable desde el CLI.
- **El núcleo contable**: modelo canónico del comprobante, validación previa, construcción del
  asiento y **partida doble comprobada antes de escribir un solo byte** — si no cuadra, no se
  exporta.
- **Lectores**: XML UBL de SUNAT (con `defusedxml`), TXT del SIRE y archivos sueltos.
- **Drivers de salida**: CONCAR (`.xlsx`, 41 columnas), SIRE (`.txt`) y CSV genérico.
- **Reglas peruanas que rompen cualquier modelo genérico**: detracción en dos tiempos, recibo por
  honorarios sin crédito fiscal, nota de crédito que invierte el asiento, moneda extranjera con su
  tipo de cambio, y la fecha del asiento del comprobante extemporáneo.
- **Comparador contra SUNAT**: enfrenta nuestro TXT con la exportación del detalle del SIRE.
- **PCGE 2026**: adaptación del plan contable.
- **CLI** (`contaperu`) y **servidor MCP** (`contaperu-mcp`), que devuelve el Excel como archivo, no
  como texto, y admite publicarse tras un proxy declarando el dominio.
- 148 tests, sin red y sin credenciales, sobre Python 3.11, 3.12 y 3.13.

<!-- Los enlaces de comparación. Cada versión va contra la ANTERIOR QUE SE ETIQUETÓ, que no siempre es la de arriba:
     6 de las 44 secciones nunca tuvieron tag —3.8.0, 3.5.1, 0.6.0, 0.5.0, 0.4.0, 0.2.0— y por eso no llevan
     enlace. Las 0.x no llegaron a PyPI y algunas no se etiquetaron; la 3.5.1 y la 3.8.0 se documentaron pero se
     publicaron dentro de la siguiente. Un `compare/vA...vB` con un tag que no existe da 404, así que no se inventan:
     hasta hoy el de la 0.2.0 era justo eso. Si alguna vez se etiquetan, su enlace entra aquí y se recalcula el de
     la versión siguiente. -->
[5.3.0]: https://github.com/contaperu/contaperu/compare/v5.2.0...v5.3.0
[5.2.0]: https://github.com/contaperu/contaperu/compare/v5.1.0...v5.2.0
[5.1.0]: https://github.com/contaperu/contaperu/compare/v5.0.0...v5.1.0
[5.0.0]: https://github.com/contaperu/contaperu/compare/v4.3.0...v5.0.0
[4.3.0]: https://github.com/contaperu/contaperu/compare/v4.2.2...v4.3.0
[4.2.2]: https://github.com/contaperu/contaperu/compare/v4.2.1...v4.2.2
[4.2.1]: https://github.com/contaperu/contaperu/compare/v4.2.0...v4.2.1
[4.2.0]: https://github.com/contaperu/contaperu/compare/v4.1.0...v4.2.0
[4.1.0]: https://github.com/contaperu/contaperu/compare/v4.0.0...v4.1.0
[4.0.0]: https://github.com/contaperu/contaperu/compare/v3.10.0...v4.0.0
[3.10.0]: https://github.com/contaperu/contaperu/compare/v3.9.0...v3.10.0
[3.9.0]: https://github.com/contaperu/contaperu/compare/v3.7.0...v3.9.0
[3.7.0]: https://github.com/contaperu/contaperu/compare/v3.6.0...v3.7.0
[3.6.0]: https://github.com/contaperu/contaperu/compare/v3.5.0...v3.6.0
[3.5.0]: https://github.com/contaperu/contaperu/compare/v3.4.0...v3.5.0
[3.4.0]: https://github.com/contaperu/contaperu/compare/v3.3.0...v3.4.0
[3.3.0]: https://github.com/contaperu/contaperu/compare/v3.2.0...v3.3.0
[3.2.0]: https://github.com/contaperu/contaperu/compare/v3.1.0...v3.2.0
[3.1.0]: https://github.com/contaperu/contaperu/compare/v3.0.0...v3.1.0
[3.0.0]: https://github.com/contaperu/contaperu/compare/v2.7.0...v3.0.0
[2.7.0]: https://github.com/contaperu/contaperu/compare/v2.6.1...v2.7.0
[2.6.1]: https://github.com/contaperu/contaperu/compare/v2.6.0...v2.6.1
[2.6.0]: https://github.com/contaperu/contaperu/compare/v2.5.1...v2.6.0
[2.5.1]: https://github.com/contaperu/contaperu/compare/v2.5.0...v2.5.1
[2.5.0]: https://github.com/contaperu/contaperu/compare/v2.4.0...v2.5.0
[2.4.0]: https://github.com/contaperu/contaperu/compare/v2.3.0...v2.4.0
[2.3.0]: https://github.com/contaperu/contaperu/compare/v2.2.0...v2.3.0
[2.2.0]: https://github.com/contaperu/contaperu/compare/v2.1.0...v2.2.0
[2.1.0]: https://github.com/contaperu/contaperu/compare/v2.0.0...v2.1.0
[2.0.0]: https://github.com/contaperu/contaperu/compare/v1.4.0...v2.0.0
[1.4.0]: https://github.com/contaperu/contaperu/compare/v1.3.0...v1.4.0
[1.3.0]: https://github.com/contaperu/contaperu/compare/v1.2.1...v1.3.0
[1.2.1]: https://github.com/contaperu/contaperu/compare/v1.2.0...v1.2.1
[1.2.0]: https://github.com/contaperu/contaperu/compare/v1.1.0...v1.2.0
[1.1.0]: https://github.com/contaperu/contaperu/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/contaperu/contaperu/compare/v0.10.0...v1.0.0
[0.10.0]: https://github.com/contaperu/contaperu/compare/v0.9.0...v0.10.0
[0.9.0]: https://github.com/contaperu/contaperu/compare/v0.8.0...v0.9.0
[0.8.0]: https://github.com/contaperu/contaperu/compare/v0.7.0...v0.8.0
[0.7.0]: https://github.com/contaperu/contaperu/releases/tag/v0.7.0
