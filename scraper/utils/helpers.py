"""
Funciones auxiliares para el scraper
"""

import re
import logging
from typing import Optional, Dict, Any, List

logger = logging.getLogger(__name__)


def validar_cedula(cedula: str) -> bool:
    """
    Valida formato de cédula colombiana.
    
    Args:
        cedula: Número de cédula a validar
        
    Returns:
        True si la cédula es válida
    """
    if not cedula:
        return False
    
    # Remover espacios, puntos y guiones
    cedula_limpia = re.sub(r'[\s.\-]', '', cedula)
    
    # Debe ser numérica y tener entre 7 y 10 dígitos
    if not cedula_limpia.isdigit():
        return False
    
    if len(cedula_limpia) < 6 or len(cedula_limpia) > 11:
        return False
    
    return True


def limpiar_cedula(cedula: str) -> str:
    """
    Limpia una cédula removiendo espacios, puntos y guiones.
    
    Args:
        cedula: Cédula a limpiar
        
    Returns:
        Cédula limpia
    """
    if not cedula:
        return ''
    
    return re.sub(r'[\s.\-]', '', str(cedula))


def corregir_encoding_mal_interpretado(texto: str) -> str:
    """
    Corrige texto que fue decodificado incorrectamente.
    Patrones comunes cuando UTF-8 se interpreta como Windows-1252.
    
    Args:
        texto: Texto con encoding incorrecto
        
    Returns:
        Texto corregido
    """
    if not texto:
        return ''
    
    # Mapeo de bytes UTF-8 mal interpretados como Windows-1252
    # Usar códigos unicode para evitar problemas de encoding en el código fuente
    correcciones = [
        ('\xc3\xb1', 'ñ'),  # ñ
        ('\xc3\xb3', 'ó'),  # ó
        ('\xc3\xad', 'í'),  # í
        ('\xc3\xa1', 'á'),  # á
        ('\xc3\xa9', 'é'),  # é
        ('\xc3\xba', 'ú'),  # ú
        ('\xc3\x91', 'Ñ'),  # Ñ
        ('\xc3\x93', 'Ó'),  # Ó
        ('\xc3\x8d', 'Í'),  # Í
        ('\xc3\x81', 'Á'),  # Á
        ('\xc3\x89', 'É'),  # É
        ('\xc3\x9a', 'Ú'),  # Ú
    ]
    
    texto_corregido = texto
    for incorrecto, correcto in correcciones:
        texto_corregido = texto_corregido.replace(incorrecto, correcto)
    
    # Patrón adicional: "Ã" + vocal mayúscula
    # CIRUGÃA -> CIRUGÍA
    import re
    patron_vocal = {
        'A': 'ÍA',
        'E': 'ÍE',
        'I': 'ÍI',
        'O': 'ÍO',
        'U': 'ÍU',
    }
    for vocal, reemplazo in patron_vocal.items():
        texto_corregido = texto_corregido.replace('Ã' + vocal, reemplazo)
    
    return texto_corregido


def normalizar_texto(texto: str) -> str:
    """
    Normaliza texto removiendo espacios extra y caracteres especiales.
    
    Args:
        texto: Texto a normalizar
        
    Returns:
        Texto normalizado
    """
    if not texto:
        return ''
    
    # Primero corregir encoding mal interpretado
    texto = corregir_encoding_mal_interpretado(texto)
    
    # Remover espacios múltiples
    texto = ' '.join(texto.split())
    
    # Remover caracteres de control
    texto = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', texto)
    
    return texto.strip()


def limpiar_departamento(departamento: str) -> str:
    """
    Limpia el nombre del departamento removiendo prefijos comunes.
    
    Ejemplos:
        "DEPARTAMENTO MEDICINA INTERNA" -> "Medicina Interna"
        "DEPARTAMENTO DE CIRUGIA" -> "Cirugia General"
    
    Args:
        departamento: Nombre del departamento a limpiar
        
    Returns:
        Nombre del departamento limpio y normalizado
    """
    if not departamento:
        return ''
    
    # Normalizar primero
    dept = departamento.strip().upper()
    
    # Patrones a remover del inicio
    prefijos = [
        r'^DEPARTAMENTO\s+DE\s+',
        r'^DEPARTAMENTO\s+',
        r'^DEPTO\.\s*DE\s+',
        r'^DEPTO\s+DE\s+',
        r'^DEPTO\.\s*',
        r'^DEPTO\s+',
        r'^DE\s+',  # Remover "DE " al inicio
    ]
    
    for prefijo in prefijos:
        dept = re.sub(prefijo, '', dept, flags=re.IGNORECASE)
    
    # Limpiar espacios múltiples
    dept = ' '.join(dept.split())
    dept = dept.strip()
    
    # Mapa de normalización de departamentos (igual que const.gs)
    NAMES_DEPARTAMENT = {
        'ANESTESIA': 'Anestesiología',
        'ATENCION PREHOSPITALARIA': 'Atención Prehospitalaria',
        'CIRUGIA': 'Cirugia General',
        'OBSTETRICIA Y GINECOLOGIA': 'Ginecología y Obstetricia',
        'MEDICINA FAMILIAR': 'Medicina Familiar',
        'MEDICINA FISICA Y REHABLITACION': 'Medicina Física y Rehabilitación',
        'MEDICINA INTERNA': 'Medicina Interna',
        'PATOLOGIA': 'Patología',
        'PEDIATRIA': 'Pediatría',
        'PSIQUIATRIA': 'Psiquiatría',
        'ESCUELA': 'Escuela',
        'MICROBIOLOGIA': 'Microbiología',
        'CIENCIAS FISIOLOGICAS': 'Ciencias Fisiológicas',
        'MORFOLOGIA': 'Morfología',
        'NO APLICA': 'No aplica',
        'CIRUGIA PEDIATRICA': 'Cirugía Pediátrica',
        'NEUROCIRUGIA': 'Neurocirugía',
        'OFTALMOLOGIA': 'Oftalmología',
        'ORTOPEDIA': 'Ortopedia',
        'OTORRINO': 'Otorrino',
        'UROLOGIA': 'Urología',
        'CIRUGIA PLASTICA': 'Cirugía plástica',
        'DERMATOLOGIA': 'Dermatología',
        'RADIODIAGNOSTICO': 'Radiodiagnóstico',
    }
    
    # Buscar en el mapa de normalización
    return NAMES_DEPARTAMENT.get(dept, dept.title() if dept else 'Escuela')


def limpiar_escuela(escuela: str) -> str:
    """
    Limpia el nombre de la escuela removiendo prefijos comunes.
    
    Ejemplos:
        "ESCUELA DE MEDICINA" -> "Medicina"
        "DE MEDICINA" -> "Medicina"
        "ESCUELA CIENCIAS BASICAS" -> "Ciencias Básicas"
        "FACULTAD DE SALUD" -> "Salud Pública"
    
    Args:
        escuela: Nombre de la escuela a limpiar
        
    Returns:
        Nombre de la escuela limpio y normalizado
    """
    if not escuela:
        return ''
    
    # Normalizar primero
    esc = escuela.strip().upper()
    
    # Patrones a remover del inicio (orden importa: más específicos primero)
    prefijos = [
        r'^ESCUELA\s+DE\s+',
        r'^ESCUELA\s+',
        r'^FACULTAD\s+DE\s+',
        r'^FACULTAD\s+',
        r'^INSTITUTO\s+DE\s+',
        r'^INSTITUTO\s+',
        r'^DE\s+',  # Remover "DE " al inicio
    ]
    
    for prefijo in prefijos:
        esc = re.sub(prefijo, '', esc, flags=re.IGNORECASE)
    
    # Limpiar espacios múltiples
    esc = ' '.join(esc.split())
    esc = esc.strip()
    
    # Mapa de normalización de escuelas (igual que const.gs)
    NAMES_SCHOOL = {
        'BACTERIOLOGIA': 'Bacteriología y Lab. Clínico',
        'BACTERIOLOGIA Y LABORAT CLINICO': 'Bacteriología y Lab. Clínico',
        'BACTERIOLOGIA Y LABORA': 'Bacteriología y Lab. Clínico',
        'CIENCIAS BASICAS': 'Ciencias Básicas',
        'CIENCIAS FISIOLOGICAS': 'Ciencias Básicas',
        'CIENCIAS FISIOLÓGICAS': 'Ciencias Básicas',
        'MICROBIOLOGIA': 'Ciencias Básicas',
        'MICROBIOLOGÍA': 'Ciencias Básicas',
        'MORFOLOGIA': 'Ciencias Básicas',
        'MORFOLOGÍA': 'Ciencias Básicas',
        'ODONTOLOGIA': 'Odontología',
        'ENFERMERIA': 'Enfermería',
        'MEDICINA': 'Medicina',
        'SALUD PUBLICA': 'Salud Pública',
        'REHABILITACION HUMANA': 'Rehabilitación Humana',
        'REHABILITACION HUMA': 'Rehabilitación Humana',
    }
    
    # Buscar en el mapa de normalización
    escuela_normalizada = NAMES_SCHOOL.get(esc, esc.title() if esc else '')
    
    # Verificar si la escuela es realmente un departamento que debe mapearse
    # (esto ocurre cuando el sistema pone un departamento en el campo de escuela)
    escuela_desde_dept = determinar_escuela_desde_departamento(escuela_normalizada)
    if escuela_desde_dept:
        return escuela_desde_dept
    
    return escuela_normalizada


def seleccionar_cedulas_por_escuela(
    cedulas_fuente: List[str],
    filas_destino: List[List[str]],
    escuela: str,
) -> List[str]:
    """Selecciona cédulas de la fuente cuya escuela actual aparece en destino."""
    if not escuela or not escuela.strip():
        return [limpiar_cedula(cedula) for cedula in cedulas_fuente if limpiar_cedula(cedula)]

    if not filas_destino:
        raise ValueError("La hoja destino está vacía; no hay escuelas para seleccionar.")

    encabezados = [str(valor).strip().casefold() for valor in filas_destino[0]]
    try:
        indice_cedula = encabezados.index("cedula")
        indice_escuela = encabezados.index("escuela")
    except ValueError as exc:
        raise ValueError(
            "La hoja destino debe tener columnas 'Cedula' y 'Escuela' para filtrar por escuela."
        ) from exc

    cedulas_por_escuela: Dict[str, set] = {}
    nombres_escuelas: Dict[str, str] = {}
    for fila in filas_destino[1:]:
        if max(indice_cedula, indice_escuela) >= len(fila):
            continue
        cedula = limpiar_cedula(fila[indice_cedula])
        nombre_escuela = limpiar_escuela(fila[indice_escuela])
        if cedula and nombre_escuela:
            clave_escuela = nombre_escuela.casefold()
            cedulas_por_escuela.setdefault(clave_escuela, set()).add(cedula)
            nombres_escuelas.setdefault(clave_escuela, nombre_escuela)

    escuela_normalizada = limpiar_escuela(escuela)
    clave_seleccionada = escuela_normalizada.casefold()
    if clave_seleccionada not in cedulas_por_escuela:
        disponibles = ", ".join(sorted(nombres_escuelas.values())) or "(ninguna)"
        raise ValueError(
            f"No se encontró la escuela '{escuela}'. Escuelas disponibles: {disponibles}"
        )

    cedulas_objetivo = cedulas_por_escuela[clave_seleccionada]
    seleccionadas: List[str] = []
    vistas = set()
    for valor in cedulas_fuente:
        cedula = limpiar_cedula(valor)
        if cedula and cedula in cedulas_objetivo and cedula not in vistas:
            seleccionadas.append(cedula)
            vistas.add(cedula)

    if not seleccionadas:
        raise ValueError(
            f"No hay cédulas de la hoja fuente asociadas a la escuela '{nombres_escuelas[clave_seleccionada]}'."
        )

    return seleccionadas


def determinar_escuela_desde_departamento(departamento: str) -> str:
    """
    Determina la escuela correcta basándose en el departamento.
    
    Args:
        departamento: Nombre del departamento (ya normalizado)
        
    Returns:
        Nombre de la escuela correspondiente
    """
    if not departamento:
        return ''
    
    dept_upper = departamento.upper().strip()
    
    # Mapeo de departamentos a escuelas
    # Departamentos de Ciencias Básicas
    DEPARTAMENTOS_CIENCIAS_BASICAS = [
        'CIENCIAS FISIOLOGICAS',
        'CIENCIAS FISIOLÓGICAS',
        'CIENCIAS FISIO',  # Versión corta
        'FISIOLOGICAS',
        'FISIOLÓGICAS',
        'FISIO',  # Versión muy corta
        'MICROBIOLOGIA',
        'MICROBIOLOGÍA',
        'MORFOLOGIA',
        'MORFOLOGÍA'
    ]
    
    # Departamentos de Medicina
    DEPARTAMENTOS_MEDICINA = [
        'CIRUGIA',
        'CIRUGÍA',
        'CIRUGIA GENERAL',
        'MEDICINA INTERNA',
        'MEDICINA FAMILIAR',
        'MEDICINA FAMIL',
        'MEDICINA FISICA Y REHABILITACION',
        'MEDICINA FISICA Y',
        'MEDICINA FÍSICA Y REHABILITACIÓN',
        'PSIQUIATRIA',
        'PSIQUIATRÍA',
        'PATOLOGIA',
        'PATOLOGÍA',
        'ANESTESIA',
        'ANESTESIOLOGIA',
        'ANESTESIOLOGÍA',
        'OBSTETRICIA Y GINECOLOGIA',
        'OBSTETRICIA Y',
        'GINECOLOGIA Y OBSTETRICIA',
        'GINECOLOGÍA Y OBSTETRICIA',
        'PEDIATRIA',
        'PEDIATRÍA',
        'CIRUGIA PEDIATRICA',
        'CIRUGÍA PEDIÁTRICA',
        'NEUROCIRUGIA',
        'NEUROCIRUGÍA',
        'OFTALMOLOGIA',
        'OFTALMOLOGÍA',
        'ORTOPEDIA',
        'OTORRINO',
        'UROLOGIA',
        'UROLOGÍA',
        'CIRUGIA PLASTICA',
        'CIRUGÍA PLÁSTICA',
        'DERMATOLOGIA',
        'DERMATOLOGÍA',
        'RADIODIAGNOSTICO',
        'RADIODIAGNÓSTICO'
    ]
    
    # Departamentos de Salud Pública
    DEPARTAMENTOS_SALUD_PUBLICA = [
        'ADMINISTRACION Y ORGA',
        'ADMINISTRACIÓN Y ORGA',
        'ADMINISTRACION Y ORGANIZACION',
        'ADMINISTRACIÓN Y ORGANIZACIÓN',
        'SALUD PUBLICA',
        'SALUD PÚBLICA'
    ]
    
    # Verificar si pertenece a Ciencias Básicas
    for dept in DEPARTAMENTOS_CIENCIAS_BASICAS:
        if dept in dept_upper:
            return 'Ciencias Básicas'
    
    # Verificar si pertenece a Medicina
    for dept in DEPARTAMENTOS_MEDICINA:
        if dept in dept_upper:
            return 'Medicina'
    
    # Verificar si pertenece a Salud Pública
    for dept in DEPARTAMENTOS_SALUD_PUBLICA:
        if dept in dept_upper:
            return 'Salud Pública'
    
    # Si no se encuentra mapeo, retornar vacío para usar la escuela original
    return ''


def formatear_nombre_completo(
    nombre: str = '',
    apellido1: str = '',
    apellido2: str = ''
) -> str:
    """
    Formatea nombre completo combinando nombre y apellidos.
    
    Args:
        nombre: Nombre del docente
        apellido1: Primer apellido
        apellido2: Segundo apellido
        
    Returns:
        Nombre completo formateado
    """
    partes = [p for p in [nombre, apellido1, apellido2] if p and p.strip()]
    return ' '.join(partes) if partes else 'No disponible'


def parsear_horas(horas_str: str) -> int:
    """
    Parsea string de horas a entero (sin decimales).
    
    Args:
        horas_str: String con número de horas
        
    Returns:
        Número de horas como entero, 0 si no se puede parsear
    """
    if not horas_str:
        return 0
    
    # Remover espacios y caracteres no numéricos (excepto punto y coma)
    horas_limpia = re.sub(r'[^\d.,]', '', str(horas_str))
    
    # Reemplazar coma por punto
    horas_limpia = horas_limpia.replace(',', '.')
    
    try:
        # Convertir a float primero y luego tomar solo la parte entera
        return int(float(horas_limpia))
    except (ValueError, TypeError):
        logger.warning(f"No se pudo parsear horas: {horas_str}")
        return 0


def validar_periodo_id(periodo_id: Any) -> bool:
    """
    Valida que un ID de período sea numérico válido.
    
    Args:
        periodo_id: ID del período a validar
        
    Returns:
        True si es válido
    """
    try:
        periodo_int = int(periodo_id)
        return periodo_int > 0
    except (ValueError, TypeError):
        return False


def generar_id_actividad(actividad: Dict[str, Any]) -> str:
    """
    Genera un ID único para una actividad basado en sus campos clave.
    
    Args:
        actividad: Diccionario con datos de la actividad
        
    Returns:
        ID único en formato: codigo|nombre|grupo|tipo
    """
    codigo = str(actividad.get('CODIGO', '')).strip()
    nombre = str(actividad.get('NOMBRE DE ASIGNATURA', '')).strip()
    grupo = str(actividad.get('GRUPO', '')).strip()
    tipo = str(actividad.get('TIPO', '')).strip()
    
    return f"{codigo}|{nombre}|{grupo}|{tipo}".lower()

def extraer_codigo_proyecto(actividad: Dict[str, Any]) -> str:
    """
    Extrae el código del proyecto de una actividad de investigación.
    
    Args:
        actividad: Diccionario con datos de la actividad

    Returns:
        Código del proyecto de investigación
    """
    return str(actividad.get('CODIGO', '')).strip()

def deduplicar_actividades(actividades: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Elimina actividades duplicadas de una lista.
    
    Args:
        actividades: Lista de actividades
        
    Returns:
        Lista sin duplicados
    """
    if not actividades:
        return []
    
    vistos = set()
    actividades_unicas = []
    
    for actividad in actividades:
        actividad_id = generar_id_actividad(actividad)
        
        # Si el ID está vacío, mantener la actividad
        if actividad_id in ('|||', ''):
            actividades_unicas.append(actividad)
            continue
        
        # Solo agregar si no se ha visto antes
        if actividad_id not in vistos:
            vistos.add(actividad_id)
            actividades_unicas.append(actividad)
    
    return actividades_unicas


def sanitizar_valor_hoja(valor: Any) -> str:
    """
    Sanitiza un valor para ser guardado en Google Sheets.
    
    Args:
        valor: Valor a sanitizar
        
    Returns:
        String sanitizado con codificación correcta
    """
    if valor is None:
        return ''
    
    if isinstance(valor, (int, float)):
        return str(valor)
    
    if isinstance(valor, str):
        # Asegurar que la cadena esté correctamente codificada
        # Si viene de ISO-8859-1, ya debería estar decodificada correctamente
        # Solo limpiamos caracteres de control problemáticos
        valor = valor[:50000]  # Limitar longitud
        valor = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', valor)
        # Asegurar que sea una string UTF-8 válida
        if isinstance(valor, bytes):
            valor = valor.decode('utf-8', errors='replace')
        return valor
    
    return str(valor)


def parsear_periodo_label(label: str) -> Optional[Dict[str, int]]:
    """
    Parsea un label de período (ej: "2026-1") a año y término.
    
    Args:
        label: Label del período (ej: "2026-1", "2025-2")
        
    Returns:
        Diccionario con 'year' y 'term', o None si no se puede parsear
    """
    if not label:
        return None
    
    # Buscar patrón YYYY-N o YYYY - N
    match = re.search(r'(\d{4})\s*[-\s]\s*0?([12])\b', label)
    
    if match:
        year = int(match.group(1))
        term = int(match.group(2))
        return {'year': year, 'term': term}
    
    return None


def extraer_periodo_desde_texto(texto: str) -> Optional[str]:
    """
    Extrae período desde texto (ej: "2026-1", "2025-2").
    
    Args:
        texto: Texto que puede contener un período
        
    Returns:
        String del período (ej: "2026-1") o None
    """
    if not texto:
        return None
    
    match = re.search(r'(\d{4})\s*[-\s]\s*0?([12])\b', texto)
    
    if match:
        year = match.group(1)
        term = match.group(2)
        return f"{year}-{term}"
    
    return None

