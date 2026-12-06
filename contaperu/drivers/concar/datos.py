"""Los DATOS del driver CONCAR: su identidad en el contrato, la cabecera literal del Excel oficial (41 columnas,
verificada celda a celda contra `plantilla-concar.xlsx` el 23-ago-2026), la hoja y los anchos.

Aquí no hay lógica: si CONCAR cambia una columna, se toca este archivo y nada más. Hasta el 12-sep-2026 vivía en
`asiento/datos.py`, dentro del núcleo; salió a su driver con el mismo reparto que CONTASIS.
"""
from __future__ import annotations

from dataclasses import replace

from ...asiento.configuracion import CONFIGURACION_DEL_ASIENTO
from ...configuracion import Campo, Columna
from ..kit import Opciones

NOMBRE = "concar"
# Cómo se le dice a una persona (`contrato.nombre_de_pantalla`, 15.16.0): `NOMBRE` es la clave que va en `driver`.
NOMBRE_DE_PANTALLA = "CONCAR"
# Un sistema contable instalado que importa un archivo (`drivers.contrato.CANALES`).
CANAL = "legacy"
# El `fecha` no lo lee nadie al escribir: una celda de Excel lleva una fecha de verdad y el formato lo pone
# `number_format` (`xlsx.py`). Queda declarado porque es cómo se ve la columna en CONCAR.
OPCIONES = Opciones(fecha="DD/MM/AAAA", extension=".xlsx")
# Y el libro de TESORERÍA desde la 15.14.0, calcado del pago que un CONCAR real aceptó (sub-diario de bancos,
# 21-nov-2026; el archivo vive fuera del repositorio): una 42 por factura y la línea del banco al final.
FORMATOS = {"compra": "concar_xlsx", "venta": "concar_xlsx", "tesoreria": "concar_xlsx"}
CONTENT_TYPE = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
# Lo que CONCAR no puede importar sin (contrato de driver, `EXIGE`): el centro de costo en las cuentas
# que lo llevan en la columna M —el contador, 06-sep-2026: obligatorio donde de verdad se escribe— y
# una moneda con código en su Tabla General 03 (solo MN y US). Desde el 11-sep-2026 lo hace cumplir el
# propio driver; hasta entonces solo lo avisaba `diagnosticar` y lo negaba el portal por su cuenta.
# Y `detraccion` (4.1): este driver escribe la línea de la detracción con su código interno y su sigla `DR`, así que
# sin el código del Catálogo 54 la omitiría en silencio y el Excel saldría con la cuenta por pagar inflada.
EXIGE = frozenset({"centro_costo", "moneda", "detraccion"})

# Con qué cuentas nace una empresa que lleva CONCAR: **el PCGE a seis dígitos**, que es como numera este sistema.
# Hasta la 3.0 aquí solo estaba la del gasto, porque las demás ya eran las de lo general; ahora se escriben todas.
#
# **El bloque va ENTERO y visible** (John, 23-sep-2026), aunque repita lo de fábrica: un driver se lee de un vistazo
# y no obliga a ir a buscar qué hereda. Lo vigila `tests/test_cuentas_del_sistema.py`, que compara con lo general lo
# que tiene que coincidir y se pone rojo si se separan sin que nadie lo haya decidido.
#
# **`compras` y `ventas` no son configuración**: son la cuenta con la que este sistema registra habitualmente una
# compra y una venta, y de ellas **nace el plan de cuentas** de la empresa, para elegirlas comprobante a comprobante
# (`drivers.contrato.plan_base`). **No imputan solas**: hasta la 3.0 una cuenta de gasto o de ingreso por defecto
# suplía a la que nadie puso, y entonces el mes salía «listo para exportar» imputado a un comodín que nadie eligió.
#
# `631101` la eligió John (22-sep-2026) como la cuenta con la que arranca una empresa suya: TRANSPORTE DE CARGA
# (PCGE 6311). Y `701101`, la de ventas de lo general. Las dos dejaron de imputar el 23-sep-2026 y hoy son las dos
# filas con las que nace su plan.
CUENTAS_POR_DEFECTO: dict = {
    "cxp": {"PEN": "421201", "USD": "421202"},
    "cxp_detraccion": {"PEN": "421203", "USD": "421203"},
    "honorarios": {"PEN": "424101", "USD": "424102"},
    "retencion_4ta": "401721",
    "igv": "401111",
    "clientes": {"PEN": "121201", "USD": "121202"},
    "compras": "631101",                                    # John, 22-sep-2026
    "ventas": "701101",
}

# El sufijo con el que se arma un código de la T.G. 28 que la empresa no mapeó: el de SUNAT más estos dos dígitos, que
# es el patrón más común de esa tabla. Vive aquí, y no en el núcleo, porque es de CONCAR: hasta la 3.10 el asiento lo
# inventaba para todos y se lo escribía también al CSV y a STARSOFT, que llevan el código de SUNAT.
SUFIJO_T28 = "01"
# La sigla de la T.G. 06 con la que nace una empresa: la del Excel real que CONCAR aceptó. Hasta la 3.10 se llamaba
# `asiento.TIPO_DOC_DETRACCION` y era un nombre público del núcleo, que es donde no debía estar.
TIPO_DOC_DETRACCION = "DR"
# Y la de la línea del banco de un movimiento —y de toda línea cuyo documento es el vóucher, como la del ITF—: la `TL`
# del pago real que CONCAR aceptó (15.14.0). El vóucher no es un comprobante de SUNAT, así que no hay tipo de la
# Tabla 10 del que sacarla: es vocabulario de esta instalación, y por eso se configura (`tesoreria_tipo_doc`).
TIPO_DOC_TESORERIA = "TL"

# La sigla de la nota de crédito, que es de CONCAR y no de la tabla general del asiento.
#
# **CONCAR nace con `NA` para el tipo 07** (John, 2-oct-2026, contra su instalación). Es el mismo tipo de hecho que
# trajo el `DR` de arriba y las siglas de STARSOFT: lo que un sistema real tiene registrado, visto en él.
#
# Y conviene saber por qué está escrito aquí y no en la tabla general. **`NC` también existe en la T.G. 06**: la
# cabecera de la plantilla oficial, recalcada celda a celda en `CABECERA` más abajo, nombra las dos a la vez —«Si Tipo
# de Documento es 'NC', 'NA' ó 'ND'» en las columnas AA a AE, y «Si Tipo de Documento es 'NA' ó 'ND'» en la Z—. O sea
# que son dos siglas distintas de la misma tabla, no dos nombres de lo mismo. Cuál de las dos le toca al tipo 07 es de
# cada instalación, y la de la plantilla de John es `NA`.
#
# El riesgo queda dicho porque no lo avisa nada: **una sigla equivocada no da error**, el archivo entra y el
# comprobante queda registrado como otra cosa. Quien tenga `NC` la pone en su configuración y gana al defecto.
TIPOS = {"01": {"sigla": "FT"}, "02": {"sigla": "RH", "sub_diario": "15"},
         "03": {"sigla": "BV", "sub_diario": "13"}, "05": {"sigla": "BA"},
         "07": {"sigla": "NA"},      # CONSTA: la T.G. 06 de la instalación de John (2-oct-2026)
         "08": {"sigla": "ND"}, "12": {"sigla": "TK"}, "14": {"sigla": "RC"},
         "91": {"sigla": "91", "sub_diario": "19"}}   # el no domiciliado, en su registro (15.6.1)
# Escrita entera y no derivada de la general, como la de STARSOFT: así se lee de un tirón qué tiene esta instalación.
# Que las otras SIETE sigan siendo las de la tabla general lo guarda un test
# (`test_asiento_concar.py::test_concar_solo_difiere_de_la_tabla_general_en_la_nota_de_credito`), para que no se
# separen en silencio el día que una de ellas cambie.

# La sigla de un tipo en CONCAR (16.0.0): la de su T.G. 06, una o dos letras o números en mayúsculas, como las siglas
# sueltas de abajo —la de la detracción y la del banco—. Era la única sin patrón, y cada pantalla escribía el suyo; una
# de ellas exigía los dos caracteres a cualquier sistema, también a STARSOFT, que no tiene un largo documentado.
# **Vacía vale**, como un sub-diario o una cuenta vacíos: es «este tipo no tiene sigla», y eso lo detiene la
# exportación con su motivo (`tipos_sin_sigla`), no la configuración.
SIGLA_DEL_TIPO = r"^([A-Z0-9]{1,2})?$"


def _tipos_de_concar(campo: Campo) -> Campo:
    """`tipos` del asiento con las siglas de CONCAR de fábrica y el patrón de su T.G. 06 en la sigla."""
    if campo.valores is None:
        return replace(campo, por_defecto=TIPOS)
    campos = tuple(replace(c, patron=SIGLA_DEL_TIPO) if c.clave == "sigla" else c for c in campo.valores.campos)
    return replace(campo, por_defecto=TIPOS, valores=replace(campo.valores, campos=campos))


# Lo que se configura en la sección `concar`: lo que el núcleo lee al armar el asiento, y lo propio de este formato.
CONFIGURACION = (
    # Se cambia el valor por defecto del campo que el asiento ya declara, y no se declara otro: la clave sigue siendo
    # `tipos` y el núcleo la lee de ahí. Es el patrón de `drivers/starsoft/datos.py`, cuyo comentario lo explica —
    # declarar una clave propia sería tener el mismo dato dos veces. Lo mismo con el patrón de la sigla (16.0.0).
    *(_tipos_de_concar(campo) if campo.clave == "tipos" else campo
      for campo in CONFIGURACION_DEL_ASIENTO),
    # Columna E, el código de la T.G. 03. CONCAR solo admite MN y US (rechaza ME): otra moneda detiene la exportación.
    Campo("monedas_codigo", "objeto", titulo="Monedas", grupo="monedas", campos=(
        Campo("PEN", "texto", "MN", titulo="Los soles se llaman", grupo="monedas",
              ayuda="Cómo escribe tu sistema la moneda nacional."),
        Campo("USD", "texto", "US", titulo="Los dólares se llaman", grupo="monedas",
              ayuda="Ojo: CONCAR usa US, no ME."))),
    # ── Las tres Tablas Generales de la detracción ──────────────────────────────────────────────────────────────
    # Las tres viven aquí desde la 4.0. Las dos primeras estaban en `asiento/configuracion.py`, que las leía el
    # núcleo y las escribía en la línea para TODOS los destinos: también para el CSV y para STARSOFT, que trabajan
    # con el código de SUNAT y nacían con catorce mapeos de CONCAR que nunca leyeron. La línea lleva el código del
    # Catálogo 54 y este driver traduce; lo escribe su proyección (`tipo_doc_detraccion`, `codigo_interno_detraccion`).
    #
    # Columna R: la sigla de la T.G. 06, calcada del Excel real que CONCAR ACEPTÓ (set-2026). El `DT` que hubo hasta
    # entonces salía del borrador de la plantilla y nunca llegó a importarse en un CONCAR de verdad. Cada
    # contribuyente numera esa tabla a su gusto, y por eso se configura.
    Campo("detraccion_tipo_doc", "texto", TIPO_DOC_DETRACCION, titulo="Tipo de documento de la detracción",
          grupo="detracciones", patron=r"^[A-Z0-9]{1,2}$",
          ayuda="La sigla de tu Tabla General 06 para la línea de la detracción (en el Excel validado, DR)."),
    # Columna R de la línea del banco (15.14.0): la sigla de la T.G. 06 para el documento de un movimiento, que es su
    # vóucher. `TL`, la del pago que CONCAR aceptó, y como la de la detracción cada contribuyente la numera a su gusto.
    Campo("tesoreria_tipo_doc", "texto", TIPO_DOC_TESORERIA, titulo="Tipo de documento de la línea del banco",
          grupo="tipos", patron=r"^[A-Z0-9]{1,2}$",
          ayuda="La sigla de tu Tabla General 06 para la línea del banco de un pago o un cobro (en el Excel "
                "validado, TL)."),
    # Columna AI: código SUNAT del bien o servicio (3 dígitos, viene en el XML) → código interno de la T.G. 28 de
    # CONCAR (5 dígitos: el de SUNAT + 2 propios). Un código que no esté aquí sale como SUNAT + `SUFIJO_T28`.
    # QUÉ ENTRA (los más usados, no todos): todo el Anexo 3 —los servicios, que son lo que un estudio ve a diario— más
    # el transporte de bienes por vía terrestre (027) y las tres de bienes que aparecen en obra y comercio (madera,
    # arena y piedra, residuos). Fuera quedan las sectoriales (pesca, oro, minerales…): la que aparezca se añade. Los
    # siete que ya usaba un contribuyente real conservan su código interno EXACTO. Sus claves son códigos que el motor
    # reconoce, y lo vigila `tests/test_detracciones.py`: uno que no esté en la tabla del motor no llegaría nunca.
    Campo("detraccion_codigos", "mapa", {"008": "00801", "009": "00901", "010": "01001", "012": "01201",
                                         "019": "01903", "020": "02001", "021": "02101", "022": "02201",
                                         "024": "02401", "025": "02501", "026": "02601", "027": "02702",
                                         "030": "03001", "037": "03701"},
          titulo="Código de cada detracción en tu sistema", grupo="detracciones", claves=r"^[0-9]{3}$",
          ayuda="El código de tu Tabla General 28 para cada código SUNAT.",
          valores=Campo("", "texto", grupo="detracciones", patron=r"^[0-9]{2,12}$")),
    # Columna V: el área de la T.G. 26. VACÍA a propósito: es un número propio de cada
    # empresa, y uno de fábrica metería los apuntes de todo el mundo en un área que nadie eligió. No se corta a los 3
    # caracteres de la plantilla: un código cortado es OTRA área.
    Campo("detraccion_area", "texto", "", titulo="Área de la detracción", grupo="detracciones",
          patron=r"^[A-Z0-9]{0,3}$", ayuda="El código de área de tu CONCAR para la línea de la detracción (por "
                                            "ejemplo 061). Vacío, no se escribe."),
)

TIPO_CONVERSION = "V"       # CONCAR busca el T.C. en su tabla; con T.C. en G pasa a 'C' (especial)
MARCA_CONVERSION = "S"      # la columna I, «Flag de Conversión de Moneda»
COLUMNAS_IMPORTE = ("O", "P", "Q", "AD", "AE", "AK", "AL")
COLUMNAS_FECHA = ("D", "J", "T", "U", "AB", "AH")
COLUMNAS_TEXTO = ("B", "C", "E", "F", "H", "I", "K", "L", "M", "N", "R", "S", "V", "W", "X", "Y", "Z", "AA", "AI")

# La hoja de la plantilla oficial: su nombre, el panel congelado bajo las tres filas de cabecera y el autofiltro sobre
# la fila de formatos.
HOJA = "CONCAR"
PANEL = "A4"
AUTOFILTRO = "A3:AO3"

# ── Encabezados de la plantilla oficial (literal; verificado contra plantilla-concar.xlsx) ──
CABECERAS: dict[str, dict[str, str]] = {
    "titulos": {
        "A": "WE", "B": "Sub Diario", "C": "Número de Comprobante", "D": "Fecha de Comprobante",
        "E": "Código de Moneda", "F": "Glosa Principal", "G": "Tipo de Cambio", "H": "Tipo de Conversión",
        "I": "Flag de Conversión de Moneda", "J": "Fecha Tipo de Cambio", "K": "Cuenta Contable",
        "L": "Código de Anexo", "M": "Código de Centro de Costo", "N": "Debe / Haber", "O": "Importe Original",
        "P": "Importe en Dólares", "Q": "Importe en Soles", "R": "Tipo de Documento", "S": "Número de Documento",
        "T": "Fecha de Documento", "U": "Fecha de Vencimiento", "V": "Código de Area", "W": "Glosa Detalle",
        "X": "Código de Anexo Auxiliar", "Y": "Medio de Pago", "Z": "Tipo de Documento de Referencia",
        "AA": "Número de Documento Referencia", "AB": "Fecha Documento Referencia",
        "AC": "Nro Máq. Registradora Tipo Doc. Ref.", "AD": "Base Imponible Documento Referencia",
        "AE": "IGV Documento Provisión", "AF": "Tipo Referencia en estado MQ", "AG": "Número Serie Caja Registradora",
        "AH": "Fecha de Operación", "AI": "Tipo de Tasa", "AJ": "Tasa Detracción/Percepción",
        "AK": "Importe Base Detracción/Percepción Dólares", "AL": "Importe Base Detracción/Percepción Soles",
        "AM": "Tipo Cambio para 'F'", "AN": "Importe de IGV sin derecho crédito fiscal", "AO": "Tasa IGV",
    },
    "notas": {
        "A": "Contabilidad", "B": "Ver T.G. 02",
        "C": "Los dos primeros dígitos son el mes y los otros 4 siguientes un correlativo",
        "E": "Ver T.G. 03",
        "G": "Llenar  solo si Tipo de Conversión es 'C'. Debe estar entre >=0 y <=9999.999999",
        "H": "Solo: 'C'= Especial, 'M'=Compra, 'V'=Venta , 'F' De acuerdo a fecha",
        "I": "Solo: 'S' = Si se convierte, 'N'= No se convierte",
        "J": "Si  Tipo de Conversión 'F'",
        "K": "Debe existir en el Plan de Cuentas",
        "L": "Si Cuenta Contable tiene seleccionado Tipo de Anexo, debe existir en la tabla de Anexos",
        "M": "Si Cuenta Contable tiene habilitado C. Costo, Ver T.G. 05",
        "N": "'D' ó 'H'",
        "O": "Importe original de la cuenta contable. Obligatorio, debe estar entre >=0 y <=99999999999.99",
        "P": "Importe de la Cuenta Contable en Dólares. Obligatorio si Flag de Conversión de Moneda esta en 'N', debe estar entre >=0 y <=99999999999.99",
        "Q": "Importe de la Cuenta Contable en Soles. Obligatorio si Flag de Conversión de Moneda esta en 'N', debe estra entre >=0 y <=99999999999.99",
        "R": "Si Cuenta Contable tiene habilitado el Documento Referencia Ver T.G. 06",
        "S": "Si Cuenta Contable tiene habilitado el Documento Referencia Incluye Serie y Número",
        "T": "Si Cuenta Contable tiene habilitado el Documento Referencia",
        "U": "Si Cuenta Contable tiene habilitada la Fecha de Vencimiento",
        "V": "Si Cuenta Contable tiene habilitada el Area. Ver T.G. 26",
        "X": "Si Cuenta Contable tiene seleccionado Tipo de Anexo Referencia",
        "Y": "Si Cuenta Contable tiene habilitado Tipo Medio Pago. Ver T.G. 'S1'",
        "Z": "Si Tipo de Documento es 'NA' ó 'ND' Ver T.G. 06",
        "AA": "Si Tipo de Documento es 'NC', 'NA' ó 'ND', incluye Serie y Número",
        "AB": "Si Tipo de Documento es 'NC', 'NA' ó 'ND'",
        "AC": "Si Tipo de Documento es 'NC', 'NA' ó 'ND'. Solo cuando el Tipo Documento de Referencia 'TK'",
        "AD": "Si Tipo de Documento es 'NC', 'NA' ó 'ND'",
        "AE": "Si Tipo de Documento es 'NC', 'NA' ó 'ND'",
        "AF": "Si la Cuenta Contable tiene Habilitado Documento Referencia 2 y  Tipo de Documento es 'TK'",
        "AG": "Si la Cuenta Contable teien Habilitado Documento Referencia 2 y  Tipo de Documento es 'TK'",
        "AH": "Si la Cuenta Contable tiene Habilitado Documento Referencia 2. Cuando Tipo de Documento es 'TK', consignar la fecha de emision del ticket",
        "AI": "Si la Cuenta Contable tiene configurada la Tasa:  Si es '1' ver T.G. 28 y '2' ver T.G. 29",
        "AJ": "Si la Cuenta Contable tiene conf. en Tasa:  Si es '1' ver T.G. 28 y '2' ver T.G. 29. Debe estar entre >=0 y <=999.99",
        "AK": "Si la Cuenta Contable tiene configurada la Tasa. Debe ser el importe total del documento y estar entre >=0 y <=99999999999.99",
        "AL": "Si la Cuenta Contable tiene configurada la Tasa. Debe ser el importe total del documento y estar entre >=0 y <=99999999999.99",
        "AM": "Especificar solo si Tipo Conversión es 'F'. Se permite 'M' Compra y 'V' Venta.",
        "AN": "Especificar solo para comprobantes de compras con IGV sin derecho de crédito Fiscal. Se detalle solo en la cuenta 42xxxx",
        "AO": "Obligatorio para comprobantes de compras, valores validos 0,10,18.",
    },
    "formatos": {
        "A": "Tamaño/Formato", "B": "4 Caracteres", "C": "6 Caracteres", "D": "dd/mm/aaaa", "E": "2 Caracteres",
        "F": "40 Caracteres", "G": "Numérico 11, 6", "H": "1 Caracteres", "I": "1 Caracteres", "J": "dd/mm/aaaa",
        "K": "12 Caracteres", "L": "18 Caracteres", "M": "6 Caracteres", "N": "1 Carácter", "O": "Numérico 14,2",
        "P": "Numérico 14,2", "Q": "Numérico 14,2", "R": "2 Caracteres", "S": "20 Caracteres", "T": "dd/mm/aaaa",
        "U": "dd/mm/aaaa", "V": "3 Caracteres", "W": "30 Caracteres", "X": "18 Caracteres", "Y": "8 Caracteres",
        "Z": "2 Caracteres", "AA": "20 Caracteres", "AB": "dd/mm/aaaa", "AC": "20 Caracteres", "AD": "Numérico 14,2",
        "AE": "Numérico 14,2", "AF": "'MQ'", "AG": "15 caracteres", "AH": "dd/mm/aaaa", "AI": "5 Caracteres",
        "AJ": "Numérico 14,2", "AK": "Numérico 14,2", "AL": "Numérico 14,2", "AM": "1 Caracter", "AN": "Numérico 14,2",
        "AO": "Numérico 14,2",
    },
}
COLUMNAS = list(CABECERAS["titulos"].keys())      # A … AO, 41 columnas en orden
# El largo de las columnas de CÓDIGO, y el motivo por el que se declara. Hasta la 2.7 la proyección cortaba la
# serie-número a 20 caracteres **en silencio** —desde el refactor de la 0.7—, y eso es justo lo que la doctrina
# escrita en CONTASIS prohíbe: un código cortado es otro código, y el archivo entraría con una serie que no existe.
# Lo que sí se corta sigue cortándose, porque es texto libre: las dos glosas (F a 40, W a 30).
#
# **Solo se declara lo que consta.** La plantilla oficial no documenta límites de caracteres en ninguna de sus
# notas, así que aquí va el único largo que el código venía aplicando. Con datos peruanos válidos no puede
# dispararse —serie de 4 más número de hasta 8—, y por eso esto no cambia ningún archivo: es la red para el día
# que llegue un documento raro, en vez de recortarlo sin avisar.
LARGOS_DE_CODIGO = {"S": 20, "AA": 20}
# Lo que SÍ se corta, porque es texto libre: la glosa de la cabecera y la de la línea. Cortadas siguen
# diciendo lo que decían. Estaban escritas a pelo en la proyección; aquí están donde se miran los largos,
# que es como lo llevan CONTASIS (en su tabla de columnas) y STARSOFT (`LARGO_GLOSA`).
LARGOS_DE_GLOSA = {"F": 40, "W": 30}
MOTIVOS = {
    "largo": "con una serie-número más larga que su columna de CONCAR, que no se puede cortar sin cambiarla",
}

# Los anchos de columna: los de la plantilla oficial de CONCAR con los que un contador ajustó a mano sobre un archivo
# exportado, para que los datos se lean enteros (06-dic-2026, el Excel de compras de agosto). Cambió la C, el número de
# comprobante, de 18.71 a 16; la F, la glosa principal, de 41.43 a 47.09; la G, el tipo de cambio, de 18.71 a 14.45; y
# ganaron ancho propio la L (anexo), la P y la Q (importes en dólares y en soles), la S (número de documento), la U
# (vencimiento), y la AK y la AL (bases de la detracción). En las demás su archivo difiere en dos centésimas, que es lo
# que Excel redondea al guardar, y se dejaron como estaban. Las siete sin ancho —H, AD, AE, AG, AH, AN y AO— quedan al
# ancho por defecto de Excel, como en la plantilla.
ANCHOS = {
    "A": 17.29, "B": 12.71, "C": 16.0, "D": 13.71, "E": 11.71, "F": 47.09, "G": 14.45, "I": 16.71,
    "J": 14.71, "K": 15.71, "L": 15.45, "M": 16.71, "N": 12.71, "O": 18.71, "P": 14.36, "Q": 14.36, "R": 17.71,
    "S": 12.54, "T": 16.71, "U": 14.09, "V": 15.71, "W": 41.14, "X": 15.71, "Y": 18.71, "Z": 14.71, "AA": 16.71,
    "AB": 14.71, "AC": 15.71, "AF": 19.71, "AI": 17.71, "AJ": 22.71, "AK": 12.0, "AL": 12.0, "AM": 18.71,
}

# En qué columnas puede ir el centro de costo (John, 13-sep-2026: el dato se guarda una vez y la sección de cada sistema
# elige dónde sale). Cada una dice qué campo de qué línea del comprobante la llena: la M, el centro de la línea del gasto o del
# ingreso; la X, su anexo auxiliar.
COLUMNAS_ELEGIBLES = {"centro_costo": (
    # La principal, siempre: la M de la línea cuya cuenta lleva centro (`cuentas_con_centro`).
    Columna("centro_costo", "Código de Centro de Costo", {"compra": "M", "venta": "M", "tesoreria": "M"}, fija=True,
            ayuda="En la línea del gasto o del ingreso, cuando su cuenta lleva centro de costo.",
            rol="principal", campo="centro_costo"),
    # «Algunas empresas optan en colocar la columna X como referencia el centro de costo» (el contador, 09-sep-2026).
    # Sin marcar: la plantilla avisa de que X solo se llena «si Cuenta Contable tiene seleccionado Tipo de Anexo
    # Referencia», y escribirla donde no toca puede hacer que CONCAR rechace la importación. Nunca va en M y X a la vez.
    Columna("anexo_auxiliar", "Código de Anexo Auxiliar", {"compra": "X", "venta": "X", "tesoreria": "X"},
            ayuda="En la línea del gasto o del ingreso cuya cuenta NO lleva centro, como referencia. Solo si esa "
                  "cuenta tiene anexo referencia en tu CONCAR.",
            rol="principal", campo="anexo_auxiliar"),
    # El «doble anexo»: el centro también en la línea del proveedor o del cliente, como en el Excel que CONCAR aceptó.
    Columna("anexo_auxiliar_del_tercero", "Código de Anexo Auxiliar", {"compra": "X", "venta": "X", "tesoreria": "X"},
            marcada=True,
            ayuda="En la línea del proveedor o del cliente. Nunca en un recibo por honorarios, ni cuando la base se "
                  "reparte entre centros distintos.",
            rol="tercero", campo="anexo_auxiliar"),
)}
