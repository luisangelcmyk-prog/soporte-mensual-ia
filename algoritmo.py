# GENERADOR SENCILLO DE SOPORTE PDF Y LISTADO WORD
# Las bibliotecas se encargan de abrir imágenes y escribir documentos.
from pathlib import Path
from PIL import Image, ImageOps
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image as ImagenPDF, KeepTogether, PageBreak, Table
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from pypdf import PdfReader, PdfWriter
from xml.sax.saxutils import escape
import io
import shutil
import subprocess

OBLIGACIONES = {
    1: "Apoyar en el diseño y producción de piezas digitales e impresas para el desarrollo de las estrategias de Comunicación interna, las cuales se divulgarán en los diferentes canales de comunicación interna.",
    2: "Efectuar el registro y archivo fotográfico de los eventos y actividades derivadas de la comunicación interna.",
    3: "Desarrollar la conceptualización y producción de piezas gráficas para el desarrollo de eventos y/o productos de comunicación interna.",
    4: "Ejercer las demás actividades que le sean asignadas por el supervisor y/o coordinador del contrato de acuerdo con la naturaleza del objeto contractual.",
    5: "Presentar un informe mensual sobre el avance del cumplimiento del objeto de las actividades realizadas.",
    6: "Asistir a las reuniones programadas por el supervisor y/o jefe de la Subgerencia de Comunicaciones y Relacionamiento con el Usuario o las que le sean asignadas.",
    7: "Utilizar solo para el ejercicio de sus actividades, los temas, documentos e información que conozca y/o construya el contratista con ocasión del cumplimiento del objeto y las obligaciones contractuales. De ninguna manera podrá utilizar dicha información para temas ajenos a la entidad.",
    8: "Aplicar todas las medidas de seguridad necesarias para evitar la divulgación, fuga o uso no autorizado de la información que reciba o produzca."
}

def texto_obligacion(numero):
    return f"Obligación No. {numero}: {OBLIGACIONES[numero]}"

# Estas son las reglas de clasificación. Python las revisa en orden.
def clasificar(ancho, alto):
    if ancho == 1240 and alto in [413, 430]:
        return 'Banners'
    elif ancho == 1920 and alto == 1080:
        return 'Wallpapers'
    elif ancho == 1080:
        return 'Flyers'
    elif ancho == 800 and alto >= 450:
        return 'Popups'
    elif (ancho == 600 and alto == 300) or (ancho == 900 and alto in [400, 430]):
        return 'Imágenes de boletín'
    else:
        return 'Diseños varios'

# Convertir el nombre del archivo en un título legible.
def limpiar_nombre(nombre):
    """Corrección local y conservadora; no modifica los archivos originales."""
    import re
    import unicodedata
    texto = unicodedata.normalize('NFC', str(nombre)).replace('_', ' ')
    texto = re.sub(r'\s*[-–—]\s*', ' ', texto)
    terminos = {
        'comunicacion':'comunicación', 'comunicaciones':'comunicaciones',
        'comite':'comité', 'comites':'comités', 'conciliacion':'conciliación',
        'capacitacion':'capacitación', 'capacitaciones':'capacitaciones',
        'informacion':'información', 'fotografico':'fotográfico',
        'fotografica':'fotográfica', 'fotograficos':'fotográficos',
        'fotograficas':'fotográficas', 'fotografia':'fotografía', 'fotografias':'fotografías',
        'conceptualizacion':'conceptualización', 'conseptualizacion':'conceptualización',
        'diseno':'diseño', 'disenos':'diseños', 'grafico':'gráfico', 'grafica':'gráfica',
        'graficos':'gráficos', 'graficas':'gráficas', 'medicion':'medición',
        'decoracion':'decoración', 'organizacion':'organización', 'donacion':'donación',
        'produccion':'producción', 'prevencion':'prevención', 'proteccion':'protección',
        'promocion':'promoción', 'invitacion':'invitación', 'participacion':'participación',
        'renovacion':'renovación', 'evacuacion':'evacuación', 'atencion':'atención',
        'gestion':'gestión', 'reunion':'reunión', 'sesion':'sesión', 'boletin':'boletín',
        'boletines':'boletines', 'pagina':'página', 'paginas':'páginas',
        'campana':'campaña', 'campanas':'campañas', 'anos':'años', 'cumpleanos':'cumpleaños',
        'ninos':'niños', 'ninas':'niñas', 'dia':'día', 'dias':'días',
        'movil':'móvil', 'moviles':'móviles', 'electrico':'eléctrico',
        'electrica':'eléctrica', 'tecnologia':'tecnología', 'tecnico':'técnico',
        'tecnica':'técnica', 'tramite':'trámite', 'tramites':'trámites',
        'tramites':'trámites', 'publico':'público', 'publicos':'públicos',
        'ubicacion':'ubicación', 'actualizacion':'actualización', 'evaluacion':'evaluación',
        'inscripcion':'inscripción', 'seleccion':'selección', 'votacion':'votación',
        'votaciones':'votaciones', 'eleccion':'elección', 'elecciones':'elecciones',
        'induccion':'inducción', 'reinduccion':'reinducción', 'difusion':'difusión',
        'revision':'revisión', 'version':'versión', 'edicion':'edición',
        'impresion':'impresión', 'senalizacion':'señalización', 'senal':'señal',
        'periodo':'periodo', 'nomina':'nómina', 'direccion':'dirección',
        'subdireccion':'subdirección', 'administracion':'administración',
        'contratacion':'contratación', 'politica':'política', 'politicas':'políticas',
        'protocolo':'protocolo', 'aniversario':'aniversario', 'halloween':'Halloween',
        'bogota':'Bogotá', 'copasst':'COPASST', 'coppast':'COPASST', 'copast':'COPASST',
        'sst':'SST', 'sitp':'SITP', 'transmilenio':'TRANSMILENIO',
        'transmicable':'TransMiCable', 'transmizonal':'TransMiZonal',
        'secop':'SECOP', 'onedrive':'OneDrive', 'sharepoint':'SharePoint'
    }
    def corregir(m):
        palabra = m.group(0)
        nueva = terminos.get(palabra.casefold())
        if nueva is None:
            return palabra
        if nueva.islower() and palabra.isupper():
            return nueva.upper()
        if nueva.islower() and palabra[0].isupper():
            return nueva[0].upper() + nueva[1:]
        return nueva
    texto = re.sub(r'[^\W\d_]+', corregir, texto, flags=re.UNICODE)
    texto = re.sub(r'\bt\s+shop\b', 'T-Shop', texto, flags=re.I)
    texto = re.sub(r'\bpop\s*up\b', 'Pop-up', texto, flags=re.I)
    texto = re.sub(r'\s+', ' ', texto).strip()
    return texto[:1].upper() + texto[1:] if texto else texto

# Leer todos los archivos de la carpeta y sus subcarpetas.
def leer_archivos(carpeta, correcciones=None):
    carpeta = Path(carpeta)
    if not carpeta.is_dir():
        raise ValueError('No existe la carpeta de entrada.')
    correcciones = correcciones or {}
    piezas = []
    actas = []
    avisos = []
    for archivo in sorted(carpeta.rglob('*')):
        if not archivo.is_file():
            continue
        relativa = archivo.relative_to(carpeta).as_posix()
        subcarpetas = [parte.lower() for parte in archivo.relative_to(carpeta).parts[:-1]]
        extension = archivo.suffix.lower()
        if extension in ['.pdf', '.docx']:
            actas.append(archivo)
        elif extension in ['.jpg', '.jpeg', '.png']:
            try:
                with Image.open(archivo) as imagen:
                    imagen = ImageOps.exif_transpose(imagen)
                    imagen.load()
                    ancho, alto = imagen.size
            except Exception:
                avisos.append('No se pudo abrir: ' + relativa)
                continue
            tipo = clasificar(ancho, alto)
            if any('acta' in p or 'reuni' in p for p in subcarpetas) or archivo.stem.casefold().startswith('acta '):
                tipo = 'Actas de reunión'
            nombre = limpiar_nombre(archivo.stem)
            # Una foto no se identifica por tamaño: se reconoce por la carpeta.
            carpetas_foto = [p for p in subcarpetas if p.startswith('fotos') or p == 'fotografias']
            if carpetas_foto:
                tipo = 'Fotografías'
                nombre = limpiar_nombre(archivo.parent.name)
            if 'conceptualizacion' in subcarpetas:
                tipo = 'Conceptualización'
            # Permite corregir una pieza sin cambiar sus medidas ni el original.
            if relativa in correcciones:
                tipo = correcciones[relativa]['tipo']
                nombre = correcciones[relativa].get('nombre', nombre)
            piezas.append({'archivo': archivo, 'ruta': relativa, 'tipo': tipo,
                           'nombre': nombre, 'ancho': ancho, 'alto': alto})
        else:
            avisos.append('Archivo no incluido: ' + relativa)
    return piezas, actas, avisos

# Crear el soporte. ReportLab calcula los saltos de página automáticamente.
def crear_pdf(piezas, destino, periodo, incluir_reuniones=False):
    estilos = getSampleStyleSheet()
    estilos['Heading1'].textColor = colors.HexColor('#CE1535')
    contenido = []
    tipos = ['Banners', 'Flyers', 'Wallpapers', 'Popups', 'Imágenes de boletín',
             'Diseños varios', 'Fotografías', 'Conceptualización']
    anterior = None
    for tipo in tipos:
        grupo = [p for p in piezas if p['tipo'] == tipo]
        if not grupo:
            continue
        if contenido:
            contenido.append(PageBreak())
        numero = {'Fotografías': 2, 'Conceptualización': 3}.get(tipo, 1)
        if numero != anterior:
            contenido.append(Paragraph(escape(texto_obligacion(numero)), estilos['Normal']))
            contenido.append(Spacer(1, 12))
            anterior = numero
        contenido.append(Paragraph(escape(tipo), estilos['Heading1']))
        fila = []
        for pieza in grupo:
            with Image.open(pieza['archivo']) as imagen:
                imagen = ImageOps.exif_transpose(imagen).convert('RGBA')
                fondo = Image.new('RGBA', imagen.size, 'white')
                fondo.alpha_composite(imagen)
                imagen = fondo.convert('RGB')
                imagen.thumbnail((1800, 2200))
                memoria = io.BytesIO()
                imagen.save(memoria, format='JPEG', quality=87)
                memoria.seek(0)
                ancho, alto = imagen.size
            # Usar el mismo factor para ancho y alto evita deformar la imagen.
            factor = min(220 / ancho, 265 / alto)
            bloque = [Paragraph(escape(pieza['nombre']), estilos['Normal']), Spacer(1, 6),
                      ImagenPDF(memoria, width=ancho*factor, height=alto*factor), Spacer(1, 18)]
            # Dos columnas: cada fila contiene hasta dos piezas.
            fila.append(bloque)
            if len(fila) == 2:
                contenido.append(Table([fila], colWidths=[240, 240], style=[('VALIGN', (0, 0), (-1, -1), 'TOP')]))
                fila = []
        if fila:
            contenido.append(Table([fila + ['']], colWidths=[240, 240], style=[('VALIGN', (0, 0), (-1, -1), 'TOP')]))
    if incluir_reuniones or any(p['tipo'] == 'Actas de reunión' for p in piezas):
        if contenido:
            contenido.append(PageBreak())
        contenido.append(Paragraph(escape(texto_obligacion(6)), estilos['Normal']))
        contenido.append(Spacer(1, 12))
        contenido.append(Paragraph('Reuniones', estilos['Heading1']))
        for pieza in piezas:
            if pieza['tipo'] != 'Actas de reunión':
                continue
            with Image.open(pieza['archivo']) as original:
                imagen = ImageOps.exif_transpose(original).convert('RGB')
                imagen.thumbnail((1800, 2200))
                memoria = io.BytesIO()
                imagen.save(memoria, format='JPEG', quality=92)
                memoria.seek(0)
                ancho, alto = imagen.size
            factor = min(470 / ancho, 510 / alto)
            contenido.append(KeepTogether([ImagenPDF(memoria, width=ancho*factor, height=alto*factor), Spacer(1, 12)]))
    if not contenido:
        contenido.append(Paragraph('No se suministraron imágenes.', estilos['Normal']))
    def encabezado(canvas, documento):
        canvas.setFillColor(colors.HexColor('#CE1535'))
        canvas.rect(0, 750, 612, 30, stroke=0, fill=1)
        canvas.setFillColor(colors.white)
        canvas.setFont('Helvetica-Bold', 15)
        canvas.drawString(48, 760, 'SOPORTE DE ACTIVIDADES')
        canvas.setFillColor(colors.black)
        canvas.setFont('Helvetica', 9)
        canvas.drawString(48, 732, periodo[:95])
        canvas.drawRightString(564, 25, 'Página ' + str(documento.page))
    SimpleDocTemplate(str(destino), pagesize=(612, 792), topMargin=85,
                      bottomMargin=45, leftMargin=60, rightMargin=60).build(
                          contenido, onFirstPage=encabezado, onLaterPages=encabezado)

# Añadir las actas completas al final. Los DOCX se convierten con LibreOffice.
def agregar_actas(pdf_imagenes, actas, destino, temporal):
    escritor = PdfWriter()
    escritor.append(str(pdf_imagenes))
    paginas_actas = 0
    for acta in actas:
        pdf_acta = acta
        if acta.suffix.lower() == '.docx':
            programa = shutil.which('libreoffice') or shutil.which('soffice')
            if not programa:
                raise RuntimeError('Instala LibreOffice o convierte las actas a PDF antes de ejecutar.')
            carpeta_acta = Path(temporal) / str(paginas_actas)
            carpeta_acta.mkdir(parents=True, exist_ok=True)
            subprocess.run([programa, '-env:UserInstallation=' + (carpeta_acta/'perfil').resolve().as_uri(),
                            '--headless', '--convert-to', 'pdf', '--outdir', str(carpeta_acta), str(acta)],
                           check=True, capture_output=True, timeout=120)
            pdf_acta = carpeta_acta / (acta.stem + '.pdf')
        lector = PdfReader(str(pdf_acta))
        if not lector.pages:
            raise ValueError('Acta sin páginas: ' + acta.name)
        paginas_actas += len(lector.pages)
        escritor.append(str(pdf_acta))
    escritor.write(str(destino))
    escritor.close()
    return paginas_actas

# Agrupar exclusivamente en el listado Word, no en el soporte PDF.
def agrupar_listado(piezas, tipo):
    import re
    from collections import Counter
    etiquetas = {
        'Banners': ('banner', 'banners'),
        'Flyers': ('flyer', 'flyers'),
        'Wallpapers': ('wallpaper', 'wallpapers'),
        'Popups': ('pop-up', 'pop-ups'),
        'Imágenes de boletín': ('imagen de boletín', 'imágenes de boletín'),
        'Diseños varios': ('diseño', 'diseños'),
        'Conceptualización': ('pieza', 'piezas'),
    }
    singular, plural = etiquetas[tipo]
    prefijos = {
        'Banners': r'banners?',
        'Flyers': r'flyers?',
        'Wallpapers': r'wallpapers?',
        'Popups': r'pop[- ]?ups?',
        'Imágenes de boletín': r'(?:imágen(?:es)? de boletín|imagen de boletín|boletín|boletines)',
        'Diseños varios': r'diseños?',
        'Conceptualización': r'piezas?',
    }
    nombres = []
    for pieza in piezas:
        nombre = limpiar_nombre(pieza['nombre'])
        nombre = re.sub(r'^' + prefijos[tipo] + r'(?:\s*\d{1,2})?\s+', '', nombre, flags=re.I).strip()
        # Solo números finales separados; se conservan años de cuatro cifras
        # y números dentro del nombre (por ejemplo, "27 años").
        m = re.fullmatch(r'(.+?)\s+(?:\((\d{1,3})\)|(\d{1,3}))', nombre)
        base = m.group(1).strip() if m else nombre
        nombres.append((nombre, base, m is not None))
    candidatos = Counter(base.casefold() for _, base, _ in nombres)
    grupos = {}
    for nombre, base, numerado in nombres:
        # No quitar un número aislado si no hay otra pieza del mismo nombre base.
        titulo = base if numerado and candidatos[base.casefold()] > 1 else nombre
        clave = titulo.casefold()
        if clave not in grupos:
            grupos[clave] = [titulo, 0]
        grupos[clave][1] += 1
    for titulo, cantidad in grupos.values():
        if titulo and not titulo.split()[0].isupper() and not titulo.startswith(('TransMiCable', 'TransMiZonal', 'OneDrive', 'SharePoint', 'Halloween', 'Bogotá', 'T-Shop')):
            titulo = titulo[0].lower() + titulo[1:]
        yield f'{cantidad} {plural} {titulo}' if cantidad > 1 else f'{singular.capitalize()} {titulo}'

# Crear el Word para copiar y pegar en el portal.
def crear_word(piezas, actas, destino, periodo):
    documento = Document()
    normal = documento.styles['Normal']
    normal.font.name = 'Calibri'
    normal.font.size = Pt(11)
    documento.styles['Title'].font.color.rgb = RGBColor(0, 0, 0)
    # Quitar bordes decorativos heredados de la plantilla de Word.
    for borde in documento.styles.element.xpath('.//w:pBdr'):
        borde.getparent().remove(borde)
    documento.add_paragraph('Listado de actividades', style='Title')
    documento.add_paragraph(periodo)
    documento.add_paragraph('Revisar nombres, cantidades y obligaciones antes de copiar al portal.')
    documento.add_heading(texto_obligacion(1), level=1)
    documento.add_paragraph('Actividad 1')
    for tipo in ['Banners', 'Flyers', 'Wallpapers', 'Popups', 'Imágenes de boletín', 'Diseños varios']:
        grupo = [p for p in piezas if p['tipo'] == tipo]
        if grupo:
            documento.add_heading(tipo + ' (' + str(len(grupo)) + ')', level=2)
            for actividad in agrupar_listado(grupo, tipo):
                documento.add_paragraph(actividad, style='List Bullet')
    documento.add_paragraph('Evidencia 1: [Enlace del soporte]')
    documento.add_heading(texto_obligacion(2), level=1)
    documento.add_paragraph('Actividad 1')
    eventos = []
    for pieza in piezas:
        if pieza['tipo'] == 'Fotografías' and pieza['nombre'] not in eventos:
            eventos.append(pieza['nombre'])
    for evento in eventos:
        documento.add_paragraph(evento, style='List Bullet')
    if not eventos:
        documento.add_paragraph('No se suministraron registros fotográficos.')
    documento.add_paragraph('Evidencia 1: [Enlace del soporte]')
    documento.add_heading(texto_obligacion(3), level=1)
    documento.add_paragraph('Actividad 1')
    conceptos = [p for p in piezas if p['tipo'] == 'Conceptualización']
    for actividad in agrupar_listado(conceptos, 'Conceptualización'):
        documento.add_paragraph(actividad, style='List Bullet')
    if not conceptos:
        documento.add_paragraph('Completar manualmente si se realizaron actividades de conceptualización.')
    documento.add_paragraph('Evidencia 1: [Enlace del soporte]')
    for numero in (4, 5):
        documento.add_heading(texto_obligacion(numero), level=1)
        documento.add_paragraph('Actividad 1')
        documento.add_paragraph('Completar y verificar el cumplimiento durante el periodo.')
        documento.add_paragraph('Evidencia 1: [Enlace del soporte]')
    documento.add_heading(texto_obligacion(6), level=1)
    documento.add_paragraph('Actividad 1')
    for acta in actas:
        documento.add_paragraph(limpiar_nombre(acta.stem), style='List Bullet')
    for pieza in piezas:
        if pieza['tipo'] == 'Actas de reunión':
            documento.add_paragraph(pieza['nombre'], style='List Bullet')
    if not actas and not any(p['tipo'] == 'Actas de reunión' for p in piezas):
        documento.add_paragraph('No se suministraron actas.')
    documento.add_paragraph('Evidencia 1: [Enlace del soporte]')
    for numero in (7, 8):
        documento.add_heading(texto_obligacion(numero), level=1)
        documento.add_paragraph('Actividad 1')
        documento.add_paragraph('Completar y verificar el cumplimiento durante el periodo.')
        documento.add_paragraph('Evidencia 1')
    documento.save(str(destino))

# Esta función ejecuta el proceso completo en orden.
def generar(carpeta, salida, periodo, correcciones=None):
    piezas, actas, avisos = leer_archivos(carpeta, correcciones)
    if not piezas and not actas:
        raise ValueError('No hay imágenes ni actas válidas en la carpeta.')
    tipos_validos = ['Banners', 'Flyers', 'Wallpapers', 'Popups', 'Imágenes de boletín',
                     'Diseños varios', 'Fotografías', 'Conceptualización']
    for pieza in piezas:
        if pieza['tipo'] not in tipos_validos:
            raise ValueError('Tipo no válido: ' + pieza['tipo'])
    salida = Path(salida)
    salida.mkdir(parents=True, exist_ok=True)
    temporal = salida / 'temporal'
    temporal.mkdir(exist_ok=True)
    crear_pdf(piezas, temporal/'imagenes.pdf', periodo, incluir_reuniones=bool(actas))
    paginas_actas = agregar_actas(temporal/'imagenes.pdf', actas, salida/'soporte_actividades.pdf', temporal)
    crear_word(piezas, actas, salida/'listado_actividades.docx', periodo)
    import csv
    with (salida/'inventario.csv').open('w', encoding='utf-8-sig', newline='') as archivo:
        tabla = csv.writer(archivo)
        tabla.writerow(['Archivo', 'Tipo', 'Nombre', 'Ancho', 'Alto'])
        for p in piezas:
            tabla.writerow([p['ruta'], p['tipo'], p['nombre'], p['ancho'], p['alto']])
    (salida/'avisos.txt').write_text('\n'.join(avisos) or 'Sin avisos.', encoding='utf-8')
    shutil.rmtree(temporal)
    print('Proceso terminado:', len(piezas), 'imágenes y', len(actas), 'actas.')
    return piezas, actas, paginas_actas
