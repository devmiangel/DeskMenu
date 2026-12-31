<p align="center"><img src="assets/deskmenu.png" width="128" alt="Icono de DeskMenu"></p>

# DeskMenu

Menú radial para Windows. Mantén una tecla, apunta con el ratón y suelta para abrir programas, carpetas, archivos o páginas web.

- **Secciones desplegables:** al pasar por una sección aparecen sus elementos.
- **Personalizable sin código:** secciones, elementos, color y atajo se cambian desde una ventana.
- **Panel del equipo:** CPU, memoria, disco y batería.

## Instalación

Necesitas Windows 10 u 11 y Python 3.10 o posterior.

```
py -m pip install -r requirements.txt
```

Después abre `main.pyw` con doble clic. El programa queda en segundo plano, con un icono junto al reloj.

## Uso

| Acción | Resultado |
|---|---|
| Mantener `Alt+Q` | Abre la rueda |
| Pasar por una sección | Despliega sus elementos |
| Soltar la tecla sobre un elemento | Lo abre |
| Soltar en el centro, o `Esc` | Cancela |
| Tocar `Alt+Q` brevemente | Deja la rueda abierta para elegir con clic |
| Rueda del ratón, o `←` `→` | Recorre los elementos de la sección |
| Clic derecho en la rueda | Abre la ventana Personalizar |

Para cerrar el programa, haz clic derecho en el icono junto al reloj y elige **Salir**.

## Personalización

Abre **Personalizar** con clic derecho en la rueda o doble clic en el icono junto al reloj.

- Los botones agregan programas, carpetas o páginas web. También puedes arrastrar archivos desde el Explorador.
- Doble clic cambia un nombre; arrastrar cambia el orden.
- Caben hasta 12 secciones con 12 elementos cada una.
- Quitar un elemento del menú no borra el archivo.

La configuración se guarda en `menu_radial.json`, que se crea al abrir el programa por primera vez. También se puede editar a mano:

```json
{
  "tecla": "Alt+Q",
  "color": "#3B82C4",
  "secciones": [
    {
      "nombre": "Trabajo",
      "items": [
        ["Editor", "Visual Studio Code.lnk"],
        ["Descargas", "%USERPROFILE%/Downloads"],
        ["GitHub", "https://github.com"]
      ]
    }
  ]
}
```

Las rutas relativas parten del escritorio. El archivo contiene accesos personales, por eso está en `.gitignore`.

## Seguridad

- **No uses un `menu_radial.json` de alguien en quien no confíes.** El menú abre lo que diga ese archivo, y un nombre conocido puede apuntar a otro programa.
- **No lo ejecutes como administrador.** No lo necesita, y todo lo que abras heredaría esos permisos.
- Las rutas de red (`\\servidor\carpeta`) no se consultan al iniciar y piden confirmación antes de abrirse.
- La captura del fondo se queda en memoria y se borra al cerrar la rueda. El código de DeskMenu no envía datos a internet.

## Estructura

```
main.pyw            punto de entrada: lo único que se ejecuta
requirements.txt    dependencias
assets/             icono en .ico y .png
deskmenu/
  config.py         lee y guarda la configuración
  items.py          secciones, elementos y cómo se abren
  hotkey.py         atajo de teclado global
  geometry.py       qué señala el ratón
  wheel.py          ventana de la rueda
  view.py           dibujo de la rueda y los paneles
  drawing.py        piezas básicas de dibujo
  editor.py         ventana Personalizar
  dialogs.py        avisos y confirmaciones
  screen.py         fondo desenfocado
  stats.py          datos del equipo
  tray.py           icono junto al reloj
  icon.py           dibujo del icono
```

## Problemas frecuentes

- **No pasa nada al abrirlo:** ejecuta `py main.pyw` en una terminal para ver el error. Suele faltar instalar las dependencias.
- **El atajo ya está en uso:** puede que DeskMenu ya esté abierto. Si no, cambia `"tecla"` en `menu_radial.json`.
- **Un elemento dice "No encontrado":** el archivo se movió o cambió de nombre. Quítalo y agrégalo otra vez.
- **No aparece sobre un juego:** la rueda puede no verse en pantalla completa exclusiva. Prueba el modo ventana sin bordes.
