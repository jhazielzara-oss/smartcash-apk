import os
import requests
import base64
import io

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.popup import Popup
from kivy.core.window import Window
from kivy.graphics import Color, RoundedRectangle
from kivy.uix.scrollview import ScrollView
from kivy.core.image import Image as CoreImage
from kivy.uix.image import Image as QRImage
from kivy.storage.jsonstore import JsonStore
from kivy.metrics import dp, sp


# IP/URL inicial si todavía no se ha guardado ninguna desde la app
SERVIDOR_POR_DEFECTO = "http://192.168.137.1:5000"
token = None

# Colores originales
FONDO = (16/255, 21/255, 47/255, 1)
PRINCIPAL = (124/255, 77/255, 255/255, 1)
TARJETA = (27/255, 33/255, 69/255, 1)
TEXTO = (1, 1, 1, 1)
SECUNDARIO = (185/255, 183/255, 216/255, 1)
VERDE = (56/255, 211/255, 159/255, 1)
ROJO = (255/255, 92/255, 112/255, 1)
AZUL = (66/255, 165/255, 1, 1)


class SmartCash(App):

    def obtener_store_config(self):
        ruta = os.path.join(self.user_data_dir, "config_servidor.json")
        return JsonStore(ruta)

    def obtener_servidor(self):
        store = self.obtener_store_config()
        if store.exists("servidor"):
            url = store.get("servidor").get("url", "").strip()
            if url:
                return url.rstrip("/")
        return SERVIDOR_POR_DEFECTO.rstrip("/")

    def guardar_servidor(self, instancia):
        nueva_url = self.campo_servidor.text.strip().rstrip("/")
        if not nueva_url:
            self.mensaje("Servidor", "Escribe una dirección válida (ej. http://192.168.137.1:5000).")
            return

        if not nueva_url.startswith(("http://", "https://")):
            nueva_url = f"http://{nueva_url}"

        store = self.obtener_store_config()
        store.put("servidor", url=nueva_url)
        self.campo_servidor.text = nueva_url
        self.mensaje("Servidor guardado", f"URL activa:\n{nueva_url}")

    def build(self):
        Window.clearcolor = FONDO
        Window.softinput_mode = "pan"

        self.contenedor = BoxLayout(
            orientation="vertical",
            padding=[dp(16), dp(14), dp(16), dp(14)],
            spacing=dp(10)
        )

        self.mostrar_login()
        return self.contenedor

    def tarjeta(self):
        caja = BoxLayout(
            orientation="vertical",
            padding=dp(18),
            spacing=dp(12),
            size_hint_y=None
        )

        caja.bind(minimum_height=caja.setter("height"))

        with caja.canvas.before:
            Color(*TARJETA)
            fondo = RoundedRectangle(
                pos=caja.pos,
                size=caja.size,
                radius=[dp(16)]
            )

        caja.bind(
            pos=lambda obj, value: setattr(fondo, "pos", value),
            size=lambda obj, value: setattr(fondo, "size", value)
        )

        return caja

    def crear_boton(self, texto, color=PRINCIPAL, accion=None):
        boton = Button(
            text=texto,
            size_hint_y=None,
            height=dp(52),
            background_normal="",
            background_color=color,
            color=TEXTO,
            bold=True,
            font_size=sp(15)
        )

        if accion:
            boton.bind(on_press=accion)

        return boton

    def crear_campo(self, texto, password=False):
        return TextInput(
            hint_text=texto,
            password=password,
            multiline=False,
            size_hint_y=None,
            height=dp(52),
            font_size=sp(16),
            background_color=FONDO,
            foreground_color=TEXTO,
            hint_text_color=SECUNDARIO,
            cursor_color=PRINCIPAL,
            padding=[dp(14), dp(14)]
        )

    def preparar_pantalla(self, titulo, accion_volver=None):
        self.contenedor.clear_widgets()

        self.contenedor.add_widget(Label(
            text=f"[b]{titulo}[/b]",
            markup=True,
            font_size=sp(24),
            color=PRINCIPAL,
            size_hint_y=None,
            height=dp(54)
        ))

        if accion_volver:
            self.contenedor.add_widget(self.crear_boton(
                "← VOLVER",
                ROJO,
                lambda x: accion_volver()
            ))

        scroll = ScrollView()

        self.panel = BoxLayout(
            orientation="vertical",
            spacing=dp(12),
            padding=dp(4),
            size_hint_y=None
        )

        self.panel.bind(minimum_height=self.panel.setter("height"))

        scroll.add_widget(self.panel)
        self.contenedor.add_widget(scroll)

    def mostrar_login(self):
        self.contenedor.clear_widgets()

        scroll = ScrollView(
            do_scroll_x=False,
            do_scroll_y=True
        )

        cuerpo = BoxLayout(
            orientation="vertical",
            spacing=dp(14),
            padding=[dp(2), dp(8), dp(2), dp(24)],
            size_hint_y=None
        )
        cuerpo.bind(minimum_height=cuerpo.setter("height"))

        cuerpo.add_widget(Label(
            text="[b]SMARTCASH[/b]",
            markup=True,
            font_size=sp(34),
            color=PRINCIPAL,
            size_hint_y=None,
            height=dp(50)
        ))

        cuerpo.add_widget(Label(
            text="CAJERO AUTOMÁTICO DIGITAL",
            font_size=sp(13),
            color=SECUNDARIO,
            size_hint_y=None,
            height=dp(22)
        ))

        # Tarjeta de configuración de servidor
        caja_srv = self.tarjeta()
        caja_srv.padding = dp(16)
        caja_srv.spacing = dp(10)
        caja_srv.add_widget(Label(
            text="[b]Servidor / Host[/b]",
            markup=True,
            font_size=sp(15),
            color=TEXTO,
            size_hint_y=None,
            height=dp(24)
        ))
        self.campo_servidor = self.crear_campo("http://192.168.137.1:5000")
        self.campo_servidor.font_size = sp(15)
        self.campo_servidor.height = dp(48)
        self.campo_servidor.text = self.obtener_servidor()
        caja_srv.add_widget(self.campo_servidor)

        btn_srv = self.crear_boton(
            "GUARDAR SERVIDOR",
            AZUL,
            self.guardar_servidor
        )
        btn_srv.height = dp(46)
        btn_srv.font_size = sp(14)
        caja_srv.add_widget(btn_srv)
        cuerpo.add_widget(caja_srv)

        # Tarjeta principal de inicio de sesión
        tarjeta = self.tarjeta()
        tarjeta.padding = dp(20)
        tarjeta.spacing = dp(14)

        tarjeta.add_widget(Label(
            text="[b]Iniciar sesión[/b]",
            markup=True,
            font_size=sp(22),
            color=TEXTO,
            size_hint_y=None,
            height=dp(36)
        ))

        self.usuario = self.crear_campo("Nombre de usuario")
        self.usuario.font_size = sp(17)
        self.usuario.height = dp(56)

        self.pin = self.crear_campo("PIN de seguridad", True)
        self.pin.font_size = sp(17)
        self.pin.height = dp(56)

        tarjeta.add_widget(self.usuario)
        tarjeta.add_widget(self.pin)

        btn_login = self.crear_boton(
            "INICIAR SESIÓN",
            PRINCIPAL,
            self.iniciar_sesion
        )
        btn_login.height = dp(56)
        btn_login.font_size = sp(16)

        tarjeta.add_widget(btn_login)
        cuerpo.add_widget(tarjeta)

        btn_registro = self.crear_boton(
            "CREAR CUENTA NUEVA",
            AZUL,
            self.pantalla_registro
        )
        btn_registro.height = dp(52)
        btn_registro.font_size = sp(15)

        btn_admin = self.crear_boton(
            "ACCESO ADMINISTRADOR",
            PRINCIPAL,
            self.pantalla_login_admin
        )
        btn_admin.height = dp(52)
        btn_admin.font_size = sp(15)

        cuerpo.add_widget(btn_registro)
        cuerpo.add_widget(btn_admin)

        scroll.add_widget(cuerpo)
        self.contenedor.add_widget(scroll)

    # -------------------------
    # LOGIN DE ADMINISTRADOR
    # -------------------------

    def pantalla_login_admin(self, instancia):
        self.preparar_pantalla("ADMINISTRADOR")

        self.panel.add_widget(Label(
            text="Acceso exclusivo para administrador",
            font_size=sp(15),
            color=SECUNDARIO,
            size_hint_y=None,
            height=dp(44)
        ))

        self.admin_usuario = self.crear_campo("Usuario administrador")
        self.admin_password = self.crear_campo(
            "Contraseña",
            True
        )

        self.panel.add_widget(self.admin_usuario)
        self.panel.add_widget(self.admin_password)

        self.panel.add_widget(self.crear_boton(
            "INICIAR SESIÓN",
            PRINCIPAL,
            self.iniciar_sesion_admin
        ))

        self.panel.add_widget(self.crear_boton(
            "VOLVER AL INICIO",
            ROJO,
            lambda x: self.mostrar_login()
        ))

    def iniciar_sesion_admin(self, instancia):
        servidor = self.obtener_servidor()
        try:
            respuesta = requests.post(
                f"{servidor}/api/admin/login",
                json={
                    "usuario": self.admin_usuario.text.strip(),
                    "password": self.admin_password.text.strip()
                },
                timeout=5
            )

            datos = respuesta.json()

            if respuesta.status_code == 200:
                self.token_admin = datos["token"]
                self.mostrar_panel_admin()
            else:
                self.mensaje(
                    "Error",
                    datos.get("error", "Acceso denegado.")
                )

        except requests.RequestException:
            self.mensaje(
                "Error",
                f"No se pudo conectar con:\n{servidor}"
            )

    # -------------------------
    # PANEL DE ADMINISTRADOR
    # -------------------------

    def mostrar_panel_admin(self):
        self.preparar_pantalla("PANEL ADMINISTRADOR")

        self.panel.add_widget(Label(
            text="Bienvenido al centro de administración",
            font_size=sp(15),
            color=SECUNDARIO,
            size_hint_y=None,
            height=dp(48)
        ))

        self.panel.add_widget(self.crear_boton(
            "USUARIOS REGISTRADOS",
            VERDE,
            self.consultar_usuarios_admin
        ))

        self.panel.add_widget(self.crear_boton(
            "BITÁCORA DE MOVIMIENTOS",
            AZUL,
            self.consultar_movimientos_admin
        ))

        self.panel.add_widget(self.crear_boton(
            "VOLVER AL INICIO",
            ROJO,
            lambda x: self.mostrar_login()
        ))

    def consultar_usuarios_admin(self, instancia):
        servidor = self.obtener_servidor()
        try:
            respuesta = requests.get(
                f"{servidor}/api/admin/usuarios",
                headers={
                    "Authorization": f"Bearer {self.token_admin}"
                },
                timeout=5
            )

            datos = respuesta.json()

            if respuesta.status_code != 200:
                self.mensaje(
                    "Error",
                    datos.get("error", "No se pudieron consultar los usuarios.")
                )
                return

            self.preparar_pantalla(
                "USUARIOS REGISTRADOS",
                lambda: self.mostrar_panel_admin()
            )

            self.panel.add_widget(Label(
                text=f"Total de usuarios: {datos['total']}",
                color=VERDE,
                font_size=sp(17),
                size_hint_y=None,
                height=dp(42)
            ))

            usuarios = datos.get("usuarios", [])

            if not usuarios:
                self.panel.add_widget(Label(
                    text="Todavía no hay usuarios registrados.",
                    font_size=sp(15),
                    color=SECUNDARIO,
                    size_hint_y=None,
                    height=dp(50)
                ))

            for usuario in usuarios:
                tarjeta = self.tarjeta()

                lbl = Label(
                    text=(
                        f"[b]{usuario['nombre']}[/b]\n"
                        f"Usuario: {usuario['usuario']}\n"
                        f"Saldo: ${usuario['saldo']:.2f}\n"
                        f"Registro: {usuario['fecha_registro']}"
                    ),
                    markup=True,
                    font_size=sp(14),
                    color=TEXTO,
                    halign="left",
                    valign="middle",
                    size_hint_y=None,
                    height=dp(105)
                )
                lbl.bind(size=lbl.setter("text_size"))
                tarjeta.add_widget(lbl)

                self.panel.add_widget(tarjeta)

        except (requests.RequestException, KeyError, TypeError, ValueError):
            self.mensaje("Error", "No se pudieron consultar los usuarios.")

    def consultar_movimientos_admin(self, instancia):
        servidor = self.obtener_servidor()
        try:
            respuesta = requests.get(
                f"{servidor}/api/admin/movimientos",
                headers={
                    "Authorization": f"Bearer {self.token_admin}"
                },
                timeout=5
            )

            datos = respuesta.json()

            if respuesta.status_code != 200:
                self.mensaje(
                    "Error",
                    datos.get("error", "No se pudo consultar la bitácora.")
                )
                return

            self.preparar_pantalla(
                "BITÁCORA DE MOVIMIENTOS",
                lambda: self.mostrar_panel_admin()
            )

            self.filtro_usuario = self.crear_campo(
                "Buscar por usuario"
            )

            self.filtro_tipo = self.crear_campo(
                "Tipo: depósito, transferencia..."
            )

            self.filtro_fecha = self.crear_campo(
                "Fecha (DD/MM/AAAA)"
            )

            self.filtro_min = self.crear_campo(
                "Cantidad mínima"
            )

            self.filtro_max = self.crear_campo(
                "Cantidad máxima"
            )

            self.panel.add_widget(self.filtro_usuario)
            self.panel.add_widget(self.filtro_tipo)
            self.panel.add_widget(self.filtro_fecha)
            self.panel.add_widget(self.filtro_min)
            self.panel.add_widget(self.filtro_max)

            self.panel.add_widget(self.crear_boton(
                "BUSCAR MOVIMIENTOS",
                PRINCIPAL,
                self.aplicar_filtros_admin
            ))

            self.panel.add_widget(Label(
                text=f"Total de movimientos: {datos['total']}",
                color=VERDE,
                font_size=sp(17),
                size_hint_y=None,
                height=dp(42)
            ))

            movimientos = datos.get("movimientos", [])

            if not movimientos:
                self.panel.add_widget(Label(
                    text="Todavía no hay movimientos.",
                    font_size=sp(15),
                    color=SECUNDARIO,
                    size_hint_y=None,
                    height=dp(50)
                ))

            for movimiento in movimientos:
                tarjeta = self.tarjeta()

                lbl = Label(
                    text=(
                        f"[b]{movimiento.get('tipo', '')}[/b]\n"
                        f"Usuario: {movimiento.get('usuario', '')}\n"
                        f"Cantidad: ${float(movimiento.get('cantidad', 0)):.2f}\n"
                        f"Fecha: {movimiento.get('fecha', '')}\n"
                        f"{movimiento.get('detalle', '')}"
                    ),
                    markup=True,
                    font_size=sp(14),
                    color=TEXTO,
                    halign="left",
                    valign="middle",
                    size_hint_y=None,
                    height=dp(115)
                )
                lbl.bind(size=lbl.setter("text_size"))
                tarjeta.add_widget(lbl)

                self.panel.add_widget(tarjeta)

        except (requests.RequestException, KeyError, TypeError, ValueError):
            self.mensaje("Error", "No se pudo consultar la bitácora.")

    # -------------------------
    # REGISTRO DE USUARIOS
    # -------------------------

    def pantalla_registro(self, instancia):
        self.preparar_pantalla("CREAR CUENTA")

        self.panel.add_widget(Label(
            text="Registra una nueva cuenta",
            font_size=sp(15),
            color=SECUNDARIO,
            size_hint_y=None,
            height=dp(40)
        ))

        self.nombre_registro = self.crear_campo("Nombre completo")
        self.usuario_registro = self.crear_campo("Nombre de usuario")
        self.pin_registro = self.crear_campo("PIN de 4 dígitos", True)
        self.confirmar_pin = self.crear_campo("Confirmar PIN", True)

        self.panel.add_widget(self.nombre_registro)
        self.panel.add_widget(self.usuario_registro)
        self.panel.add_widget(self.pin_registro)
        self.panel.add_widget(self.confirmar_pin)

        self.panel.add_widget(self.crear_boton(
            "REGISTRARME",
            VERDE,
            self.registrar_usuario
        ))

        self.panel.add_widget(self.crear_boton(
            "VOLVER AL INICIO",
            ROJO,
            lambda x: self.mostrar_login()
        ))

    def registrar_usuario(self, instancia):
        servidor = self.obtener_servidor()
        datos = {
            "nombre": self.nombre_registro.text.strip(),
            "usuario": self.usuario_registro.text.strip(),
            "pin": self.pin_registro.text.strip(),
            "confirmar_pin": self.confirmar_pin.text.strip()
        }

        try:
            respuesta = requests.post(
                f"{servidor}/api/registro",
                json=datos,
                timeout=5
            )

            resultado = respuesta.json()

            if respuesta.status_code == 201:
                self.mostrar_login()
                self.usuario.text = datos["usuario"]

                self.mensaje(
                    "Registro exitoso",
                    "Tu cuenta fue creada correctamente."
                )
            else:
                self.mensaje(
                    "Error de registro",
                    resultado.get("error", "No se pudo crear la cuenta.")
                )

        except requests.RequestException:
            self.mensaje(
                "Error",
                f"No se pudo conectar con:\n{servidor}"
            )

    # -------------------------
    # LOGIN
    # -------------------------

    def iniciar_sesion(self, instancia):
        global token
        servidor = self.obtener_servidor()

        try:
            respuesta = requests.post(
                f"{servidor}/api/login",
                json={
                    "usuario": self.usuario.text.strip(),
                    "pin": self.pin.text.strip()
                },
                timeout=5
            )

            datos = respuesta.json()

            if respuesta.status_code == 200:
                token = datos["token"]
                self.nombre_usuario = datos["nombre"]
                self.mostrar_menu(self.nombre_usuario)
            else:
                self.mensaje("Error", datos.get("error", "Error de acceso."))

        except requests.RequestException:
            self.mensaje("Error", f"No se pudo conectar con:\n{servidor}")

    # -------------------------
    # MENÚ PRINCIPAL
    # -------------------------

    def mostrar_menu(self, nombre):
        self.preparar_pantalla("SMARTCASH")

        self.panel.add_widget(Label(
            text=f"[b]¡Bienvenido![/b]\n{nombre}",
            markup=True,
            font_size=sp(19),
            color=TEXTO,
            size_hint_y=None,
            height=dp(68)
        ))

        self.panel.add_widget(self.crear_boton(
            "CONSULTAR SALDO",
            VERDE,
            self.consultar_saldo
        ))

        self.panel.add_widget(self.crear_boton(
            "DEPOSITAR DINERO",
            PRINCIPAL,
            self.pantalla_deposito
        ))

        self.panel.add_widget(self.crear_boton(
            "TRANSFERIR DINERO",
            PRINCIPAL,
            self.pantalla_transferencia
        ))

        self.panel.add_widget(self.crear_boton(
            "MOVIMIENTOS",
            AZUL,
            self.consultar_movimientos
        ))

        self.panel.add_widget(self.crear_boton(
            "VINCULAR TELEGRAM",
            VERDE,
            self.vincular_telegram
        ))

        self.panel.add_widget(self.crear_boton(
            "CERRAR SESIÓN",
            ROJO,
            self.cerrar_sesion
        ))

    # -------------------------
    # VINCULAR TELEGRAM
    # -------------------------

    def vincular_telegram(self, instancia):
        servidor = self.obtener_servidor()
        try:
            respuesta = requests.post(
                f"{servidor}/api/telegram/vincular",
                headers={"Authorization": f"Bearer {token}"},
                timeout=10
            )

            datos = respuesta.json()

            if respuesta.status_code != 200:
                self.mensaje(
                    "Telegram",
                    datos.get("error", "No se pudo generar el QR.")
                )
                return

            qr_base64 = datos.get("qr")
            enlace = datos.get("enlace", "")

            if not qr_base64:
                self.mensaje("Telegram", "No se recibió el código QR.")
                return

            imagen_bytes = base64.b64decode(qr_base64)
            textura = CoreImage(io.BytesIO(imagen_bytes), ext="png").texture

            contenido = BoxLayout(
                orientation="vertical",
                padding=dp(14),
                spacing=dp(10)
            )

            contenido.add_widget(Label(
                text="Escanea el QR desde Telegram.\nTienes 5 minutos.",
                font_size=sp(15),
                color=TEXTO,
                size_hint_y=None,
                height=dp(50)
            ))

            contenido.add_widget(QRImage(
                texture=textura,
                size_hint=(1, 0.72),
                allow_stretch=True,
                keep_ratio=True
            ))

            lbl_link = Label(
                text=enlace,
                color=SECUNDARIO,
                font_size=sp(11),
                halign="center",
                valign="middle",
                size_hint_y=None,
                height=dp(42)
            )
            lbl_link.bind(size=lbl_link.setter("text_size"))
            contenido.add_widget(lbl_link)

            popup = Popup(
                title="Vincular Telegram",
                content=contenido,
                size_hint=(0.9, 0.85)
            )

            contenido.add_widget(self.crear_boton(
                "CERRAR",
                PRINCIPAL,
                lambda x: popup.dismiss()
            ))

            popup.open()

        except (requests.RequestException, ValueError, KeyError):
            self.mensaje(
                "Telegram",
                f"No se pudo conectar con:\n{servidor}"
            )

    # -------------------------
    # CONSULTAR SALDO
    # -------------------------

    def consultar_saldo(self, instancia):
        servidor = self.obtener_servidor()
        try:
            respuesta = requests.get(
                f"{servidor}/api/saldo",
                headers={"Authorization": f"Bearer {token}"},
                timeout=5
            )

            datos = respuesta.json()

            if respuesta.status_code == 200:
                self.mensaje(
                    "Saldo disponible",
                    f"${datos['saldo']:.2f}"
                )
            else:
                self.mensaje("Error", datos.get("error", "Error al consultar."))

        except requests.RequestException:
            self.mensaje("Error", "No se pudo consultar el saldo.")

    # -------------------------
    # DEPÓSITOS
    # -------------------------

    def pantalla_deposito(self, instancia):
        self.preparar_pantalla("DEPOSITAR")

        self.panel.add_widget(Label(
            text="¿Cuánto deseas depositar?",
            font_size=sp(16),
            color=TEXTO,
            size_hint_y=None,
            height=dp(44)
        ))

        self.cantidad = self.crear_campo("Cantidad en pesos")
        self.panel.add_widget(self.cantidad)

        self.panel.add_widget(self.crear_boton(
            "CONFIRMAR DEPÓSITO",
            VERDE,
            self.depositar
        ))

        self.panel.add_widget(self.crear_boton(
            "VOLVER",
            ROJO,
            lambda x: self.mostrar_menu(self.nombre_usuario)
        ))

    def depositar(self, instancia):
        self.realizar_operacion(
            "/api/depositar",
            {"cantidad": self.cantidad.text},
            "Depósito"
        )

    # -------------------------
    # TRANSFERENCIAS
    # -------------------------

    def pantalla_transferencia(self, instancia):
        self.preparar_pantalla("TRANSFERIR")

        self.panel.add_widget(Label(
            text="Usuario destinatario:",
            font_size=sp(16),
            color=TEXTO,
            size_hint_y=None,
            height=dp(36)
        ))

        self.destinatario = self.crear_campo("Nombre de usuario")
        self.cantidad = self.crear_campo("Cantidad en pesos")

        self.panel.add_widget(self.destinatario)
        self.panel.add_widget(self.cantidad)

        self.panel.add_widget(self.crear_boton(
            "CONFIRMAR TRANSFERENCIA",
            PRINCIPAL,
            self.transferir
        ))

        self.panel.add_widget(self.crear_boton(
            "VOLVER",
            ROJO,
            lambda x: self.mostrar_menu(self.nombre_usuario)
        ))

    def transferir(self, instancia):
        self.realizar_operacion(
            "/api/transferir",
            {
                "destinatario": self.destinatario.text.strip(),
                "cantidad": self.cantidad.text
            },
            "Transferencia"
        )

    # -------------------------
    # FUNCIÓN GENERAL
    # -------------------------

    def realizar_operacion(self, ruta, datos, titulo):
        servidor = self.obtener_servidor()
        try:
            respuesta = requests.post(
                f"{servidor}{ruta}",
                json=datos,
                headers={"Authorization": f"Bearer {token}"},
                timeout=5
            )

            resultado = respuesta.json()

            if respuesta.status_code == 200:
                self.mensaje(
                    titulo,
                    resultado.get("mensaje", "Operación realizada.") +
                    f"\nSaldo: ${resultado.get('saldo', 0):.2f}"
                )

                self.mostrar_menu(self.nombre_usuario)
            else:
                self.mensaje(
                    "Error",
                    resultado.get("error", "No se pudo realizar la operación.")
                )

        except requests.RequestException:
            self.mensaje("Error", f"No se pudo conectar con:\n{servidor}")

    # -------------------------
    # HISTORIAL
    # -------------------------

    def consultar_movimientos(self, instancia):
        servidor = self.obtener_servidor()
        try:
            respuesta = requests.get(
                f"{servidor}/api/movimientos",
                headers={
                    "Authorization": f"Bearer {token}"
                },
                timeout=5
            )

            datos = respuesta.json()

            if respuesta.status_code != 200:
                self.mensaje(
                    "Error",
                    datos.get("error", "Error al consultar movimientos.")
                )
                return

            self.preparar_pantalla(
                "MIS MOVIMIENTOS",
                lambda: self.mostrar_menu(self.nombre_usuario)
            )

            movimientos = datos.get("movimientos", [])

            self.panel.add_widget(Label(
                text=f"Total de movimientos: {len(movimientos)}",
                color=VERDE,
                font_size=sp(17),
                size_hint_y=None,
                height=dp(42)
            ))

            if not movimientos:
                self.panel.add_widget(Label(
                    text="Todavía no tienes movimientos.",
                    font_size=sp(15),
                    color=SECUNDARIO,
                    size_hint_y=None,
                    height=dp(50)
                ))

            for movimiento in movimientos:
                tarjeta = self.tarjeta()

                lbl = Label(
                    text=(
                        f"[b]{movimiento.get('tipo', '')}[/b]\n"
                        f"Cantidad: ${float(movimiento.get('cantidad', 0)):.2f}\n"
                        f"Fecha: {movimiento.get('fecha', '')}\n"
                        f"{movimiento.get('detalle', '')}"
                    ),
                    markup=True,
                    font_size=sp(14),
                    color=TEXTO,
                    halign="left",
                    valign="middle",
                    size_hint_y=None,
                    height=dp(105)
                )
                lbl.bind(size=lbl.setter("text_size"))
                tarjeta.add_widget(lbl)

                self.panel.add_widget(tarjeta)

        except (requests.RequestException, KeyError, TypeError, ValueError):
            self.mensaje("Error", "No se pudo consultar el historial.")

    def aplicar_filtros_admin(self, instancia):
        servidor = self.obtener_servidor()
        parametros = {
            "usuario": self.filtro_usuario.text.strip(),
            "tipo": self.filtro_tipo.text.strip(),
            "fecha": self.filtro_fecha.text.strip(),
            "orden": "reciente"
        }

        try:
            if self.filtro_min.text.strip():
                parametros["cantidad_min"] = float(
                    self.filtro_min.text.strip()
                )

            if self.filtro_max.text.strip():
                parametros["cantidad_max"] = float(
                    self.filtro_max.text.strip()
                )

            respuesta = requests.get(
                f"{servidor}/api/admin/movimientos",
                params=parametros,
                headers={
                    "Authorization": f"Bearer {self.token_admin}"
                },
                timeout=5
            )

            datos = respuesta.json()

            if respuesta.status_code != 200:
                self.mensaje(
                    "Error",
                    datos.get("error", "No se pudo filtrar.")
                )
                return

            self.preparar_pantalla(
                "RESULTADOS DE BÚSQUEDA",
                lambda: self.consultar_movimientos_admin(None)
            )

            self.panel.add_widget(Label(
                text=f"Movimientos encontrados: {datos['total']}",
                color=VERDE,
                font_size=sp(17),
                size_hint_y=None,
                height=dp(42)
            ))

            for movimiento in datos.get("movimientos", []):
                tarjeta = self.tarjeta()

                lbl = Label(
                    text=(
                        f"[b]{movimiento.get('tipo', '')}[/b]\n"
                        f"Usuario: {movimiento.get('usuario', '')}\n"
                        f"Cantidad: ${float(movimiento.get('cantidad', 0)):.2f}\n"
                        f"Fecha: {movimiento.get('fecha', '')}\n"
                        f"{movimiento.get('detalle', '')}"
                    ),
                    markup=True,
                    font_size=sp(14),
                    color=TEXTO,
                    halign="left",
                    valign="middle",
                    size_hint_y=None,
                    height=dp(115)
                )
                lbl.bind(size=lbl.setter("text_size"))
                tarjeta.add_widget(lbl)

                self.panel.add_widget(tarjeta)

        except ValueError:
            self.mensaje("Error", "Las cantidades deben ser números válidos.")
        except (requests.RequestException, KeyError, TypeError):
            self.mensaje("Error", "No se pudo realizar la búsqueda.")

    # -------------------------
    # CERRAR SESIÓN
    # -------------------------

    def cerrar_sesion(self, instancia):
        global token
        servidor = self.obtener_servidor()

        if token:
            try:
                requests.post(
                    f"{servidor}/api/logout",
                    headers={"Authorization": f"Bearer {token}"},
                    timeout=5
                )
            except requests.RequestException:
                pass

        token = None
        self.mostrar_login()

    # -------------------------
    # MENSAJES
    # -------------------------

    def mensaje(self, titulo, texto):
        contenido = BoxLayout(
            orientation="vertical",
            padding=dp(15),
            spacing=dp(12)
        )

        lbl_msg = Label(
            text=texto,
            font_size=sp(15),
            color=TEXTO,
            halign="center",
            valign="middle"
        )
        lbl_msg.bind(size=lbl_msg.setter("text_size"))
        contenido.add_widget(lbl_msg)

        popup = Popup(
            title=titulo,
            content=contenido,
            size_hint=(0.88, 0.45)
        )

        contenido.add_widget(self.crear_boton(
            "ACEPTAR",
            PRINCIPAL,
            lambda x: popup.dismiss()
        ))

        popup.open()


if __name__ == "__main__":
    SmartCash().run()
