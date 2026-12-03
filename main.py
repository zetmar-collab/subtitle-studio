import os
import sys


def report_unhandled(kind, value, trace):
    import traceback
    from pathlib import Path
    from srtstudio.paths import local_data_root
    folder = local_data_root()/'SubtitleStudio'
    folder.mkdir(parents=True,exist_ok=True)
    # Trace locations help diagnose startup without recording exception values
    # that might contain subtitle text or other imported private data.
    (folder/'startup.log').write_text(kind.__name__+'\n'+''.join(traceback.format_tb(trace)),encoding='utf-8')
    if sys.stderr is not None:
        traceback.print_exception(kind,value,trace)


sys.excepthook = report_unhandled

if __name__ == '__main__':
    import multiprocessing
    multiprocessing.freeze_support()
    if '--mcp' in sys.argv or (getattr(sys,'frozen',False) and 'mcp' in os.path.basename(sys.executable).lower()):
        from core.mcp_server import main
        main([arg for arg in sys.argv[1:] if arg != '--mcp'])
    elif '--automation-worker' in sys.argv:
        os.environ['QT_QPA_PLATFORM']='offscreen'
        from core.automation_worker import main
        main(sys.argv[2:])
    elif '--ollama-correct' in sys.argv:
        from core.ai.ollama import main
        main(sys.argv[2:])
    elif '--slideshow' in sys.argv:
        os.environ['QT_QPA_PLATFORM']='offscreen'
        from core.media.slideshow import main
        main(sys.argv[2:])
    elif '--asr-test' in sys.argv:
        from srtstudio.smoke import run_asr
        sys.exit(run_asr(sys.argv[2], sys.argv[3]))
    elif '--create-video' in sys.argv:
        os.environ['QT_QPA_PLATFORM'] = 'offscreen'
        from core.media.create_video import main
        main(sys.argv[2:])
    elif '--join' in sys.argv:
        from core.media.join import main
        main(sys.argv[2:])
    elif '--render' in sys.argv:
        os.environ['QT_QPA_PLATFORM'] = 'offscreen'
        from core.export.worker import main
        main(sys.argv[2:])
    else:
        from PySide6.QtWidgets import QApplication
        from PySide6.QtGui import QIcon
        from ui.workspace import Workspace
        if os.name == 'nt':
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID('LocalTools.SubtitleStudio')
        app = QApplication(sys.argv)
        from core.fonts import initialize_fonts
        initialize_fonts()
        app.setApplicationName('Subtitle Studio')
        app.setOrganizationName('LocalTools')
        # Lets Linux desktops match the window with subtitle-studio.desktop.
        app.setDesktopFileName('subtitle-studio')
        if '--integration-smoke' in sys.argv or '--smoke-test' in sys.argv:
            app.setOrganizationName('LocalToolsSmoke')
            from ui.window import Window
            Window.recover = lambda self: None
        if '--automation' in sys.argv:
            # An AI-created window starts empty; existing recovery remains available
            # when opening the application normally.
            from ui.window import Window
            Window.recover = lambda self: None
        from pathlib import Path
        root = Path(getattr(sys,'_MEIPASS',Path(__file__).resolve().parent))
        app.setWindowIcon(QIcon(str(root/'assets/icon.ico')))
        workspace = Workspace()
        window = workspace.editor
        workspace.show()
        if '--automation' in sys.argv:
            index = sys.argv.index('--automation')
            workspace.automation.start(sys.argv[index+1],sys.argv[index+2])
        if '--integration-smoke' in sys.argv:
            from ui.integration_smoke import run
            run(workspace, sys.argv[2:])
        if '--smoke-test' in sys.argv:
            from PySide6.QtCore import QTimer
            from pathlib import Path
            import json
            project, screenshot = sys.argv[2:4]
            window.open_project(project)
            def play_ready():
                if window.project.video:
                    window.player.play()
                else:
                    QTimer.singleShot(100,play_ready)
            QTimer.singleShot(100,play_ready)
            QTimer.singleShot(2000,lambda: (window.player.pause(),window.player.setPosition(1700)))
            def capture():
                window.player.pause()
                window.grab().save(screenshot)
                Path(screenshot+'.json').write_text(json.dumps(dict(
                    frame=not window.preview.frame.isNull(),
                    tracks=len(window.project.tracks),logos=len(window.project.logos),
                    wave_samples=len(window.timeline.wave),
                    icon=not window.windowIcon().isNull(),
                    visual_colors=all(not button.icon().isNull() for button in (window.color,window.background,window.outline_color,window.active_color)),
                    media_error=window.player.errorString())))
                window.dirty = False
                app.quit()
            QTimer.singleShot(3500,capture)
        sys.exit(app.exec())
