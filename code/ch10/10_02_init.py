"""LineReach as a QGIS plugin: QGIS imports this folder as a package and asks it for the plugin."""


def classFactory(iface):
    """Called by QGIS when it loads the plugin; gives back the plugin object."""
    from .linereach_plugin import LineReachPlugin
    return LineReachPlugin(iface)
