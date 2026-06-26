from qgis.gui import QgsMapToolEmitPoint
from qgis.core import QgsVectorLayer, QgsFeature, QgsGeometry, QgsField, QgsProject
from qgis.PyQt.QtCore import QVariant
from qgis.PyQt.QtWidgets import QInputDialog, QAction
from qgis.PyQt.QtGui import QIcon

class InserisciPuntoTool(QgsMapToolEmitPoint):
    def __init__(self, canvas):
        super().__init__(canvas)
        self.canvas = canvas
        
    def canvasReleaseEvent(self, mouseEvent):
        nome_punto, ok = QInputDialog.getText(None, "Nuovo Punto", "Inserisci il nome del punto:")
        if not ok or not nome_punto:
            return
            
        punto_mappa = self.toMapCoordinates(mouseEvent.pos())
        nome_layer = "Punti Utente"
        layers = QgsProject.instance().mapLayersByName(nome_layer)
        
        if layers:
            layer = layers[0]
        else:
            crs_auth = self.canvas.mapSettings().destinationCrs().authid()
            layer = QgsVectorLayer(f"Point?crs={crs_auth}", nome_layer, "memory")
            layer.dataProvider().addAttributes([QgsField("Nome", QVariant.String)])
            layer.updateFields()
            QgsProject.instance().addMapLayer(layer)
            
        features = []
        feat = QgsFeature(layer.fields())
        feat.setGeometry(QgsGeometry.fromPointXY(punto_mappa))
        feat.setAttribute("Nome", nome_punto)
        features.append(feat)
        
        layer.startEditing()
        layer.dataProvider().addFeatures(features)
        layer.commitChanges()
        
        self.canvas.unsetMapTool(self)
        self.canvas.refresh()

class InserisciPuntoPlugin:
    def __init__(self, iface):
        self.iface = iface
        self.action = None

    def initGui(self):
        # Crea il pulsante che apparirà nella barra degli strumenti di QGIS
        self.action = QAction("Attiva Inserimento Punto", self.iface.mainWindow())
        self.action.triggered.connect(self.run)
        self.iface.addToolBarIcon(self.action)
        self.iface.addPluginToMenu("&Inseritore Punti", self.action)

    def unload(self):
        # Rimuove il pulsante quando il plugin viene disattivato
        self.iface.removePluginMenu("&Inseritore Punti", self.action)
        self.iface.removeToolBarIcon(self.action)

    def run(self):
        canvas = self.iface.mapCanvas()
        self.tool = InserisciPuntoTool(canvas)
        canvas.setMapTool(self.tool)
