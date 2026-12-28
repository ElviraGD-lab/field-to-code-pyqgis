"""LineReach plugin: adds the LineReach group to the Processing Toolbox and takes it away.

A module: it defines the plugin class, and prints nothing.
The algorithms and their group live in linereach_algorithm.py next to this file.
"""

from qgis.core import QgsApplication

from .linereach_algorithm import LineReachProvider


class LineReachPlugin:
    """The object QGIS keeps while the plugin is switched on."""

    def __init__(self, iface):
        self.iface = iface
        self.provider = None

    def initProcessing(self):
        """Add the LineReach group to the Processing Toolbox."""
        provider = LineReachProvider()
        if QgsApplication.processingRegistry().addProvider(provider):
            self.provider = provider

    def initGui(self):
        """Called by QGIS when the plugin is switched on in the QGIS window."""
        self.initProcessing()

    def unload(self):
        """Called by QGIS when the plugin is switched off: take the group away."""
        if self.provider is not None:
            QgsApplication.processingRegistry().removeProvider(self.provider)
            self.provider = None
