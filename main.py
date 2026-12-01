import ctypes
import sys

from PySide6.QtCore import QCoreApplication, QUrl
from PySide6.QtGui import QGuiApplication, QIcon
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuickControls2 import QQuickStyle

from holerite_qr.infrastructure.paths import recurso
from holerite_qr.ui.themes.theme_manager import ThemeManager
from holerite_qr.ui.viewmodels.funcionarios_viewmodel import FuncionariosViewModel
from holerite_qr.ui.viewmodels.main_viewmodel import MainViewModel
from holerite_qr.ui.viewmodels.relatorio_viewmodel import RelatorioViewModel

APP_ID = "holeriteqr.desktop.1"
ICONE = "holerite_qr/ui/assets/icon.ico"


def _registrar_app_windows() -> None:
    if sys.platform == "win32":
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_ID)
        except (AttributeError, OSError):
            pass


def _aplicar_icone(app: QGuiApplication) -> None:
    caminho = recurso(ICONE)
    if caminho.is_file():
        app.setWindowIcon(QIcon(str(caminho)))


def main() -> int:
    _registrar_app_windows()
    QCoreApplication.setOrganizationName("HoleriteQR")
    QCoreApplication.setApplicationName("Holerite QR")
    QQuickStyle.setStyle("Basic")

    app = QGuiApplication(sys.argv)
    _aplicar_icone(app)
    engine = QQmlApplicationEngine()

    tema = ThemeManager(app)
    view_model = MainViewModel()
    funcionarios = FuncionariosViewModel()
    relatorio = RelatorioViewModel()
    funcionarios.cadastroAlterado.connect(view_model.recarregarCadastros)
    view_model.importado.connect(funcionarios.recarregar)
    view_model.registrado.connect(relatorio.recarregar)

    ctx = engine.rootContext()
    ctx.setContextProperty("Theme", tema)
    ctx.setContextProperty("viewModel", view_model)
    ctx.setContextProperty("funcionarios", funcionarios)
    ctx.setContextProperty("relatorio", relatorio)

    engine.load(QUrl.fromLocalFile(str(recurso("holerite_qr/ui/qml/Main.qml"))))
    if not engine.rootObjects():
        return 1

    codigo = app.exec()
    del engine
    return codigo


if __name__ == "__main__":
    sys.exit(main())
