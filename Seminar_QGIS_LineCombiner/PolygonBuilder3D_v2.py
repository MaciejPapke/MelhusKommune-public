from qgis.core import (
    QgsProcessingAlgorithm,
    QgsProcessingParameterFeatureSource,
    QgsProcessingParameterBoolean,
    QgsProcessingParameterNumber,
    QgsProcessingParameterFeatureSink,
    QgsProcessingParameterField,
    QgsFeatureSink,
    QgsProcessing,
    QgsFields,
    QgsFeatureRequest,
    QgsFeature,
    QgsProcessingException,
    QgsGeometry,
    QgsGeometryCollection,
    QgsWkbTypes,
    QgsProcessingContext,
    QgsProcessingFeedback
)
from qgis.PyQt.QtCore import QCoreApplication
from qgis.core import QgsPoint

class PolygonizeZAlgorithm(QgsProcessingAlgorithm):
    INPUT = 'INPUT'
    KEEP_FIELDS = 'KEEP_FIELDS'
    Z_THRESHOLD = 'Z_THRESHOLD'
    ATTRIBUTE_FIELD = 'ATTRIBUTE_FIELD'
    OUTPUT = 'OUTPUT'
    NUM_POLYGONS = 'NUM_POLYGONS'

    def name(self):
        return 'polygonize_z'

    def displayName(self):
        return QCoreApplication.translate('PolygonizeZAlgorithm', 'Polygonize (Z) with Z-Threshold')

    def group(self):
        return QCoreApplication.translate('PolygonizeZAlgorithm', 'Vector geometry')

    def groupId(self):
        return 'vectorgeometry'

    def shortHelpString(self):
        return QCoreApplication.translate('PolygonizeZAlgorithm', 'Creates a 3D polygon (PolygonZ) layer from the input lines layer, considering Z-threshold for disjoint lines.')

    def initAlgorithm(self, config=None):
        self.addParameter(QgsProcessingParameterFeatureSource(
            self.INPUT,
            QCoreApplication.translate('PolygonizeZAlgorithm', 'Input line layer'),
            [QgsProcessing.TypeVectorLine]
        ))

        self.addParameter(QgsProcessingParameterBoolean(
            self.KEEP_FIELDS,
            QCoreApplication.translate('PolygonizeZAlgorithm', 'Keep table structure of line layer'),
            defaultValue=False
        ))

        self.addParameter(QgsProcessingParameterNumber(
            self.Z_THRESHOLD,
            QCoreApplication.translate('PolygonizeZAlgorithm', 'Z-Threshold (meters)'),
            QgsProcessingParameterNumber.Double,
            defaultValue=0.5
        ))

        self.addParameter(QgsProcessingParameterField(
            self.ATTRIBUTE_FIELD,
            'Attribute Field to match (optional)',
            parentLayerParameterName=self.INPUT,
            type=QgsProcessingParameterField.Numeric,
            optional=True
        ))

        self.addParameter(QgsProcessingParameterFeatureSink(
            self.OUTPUT,
            QCoreApplication.translate('PolygonizeZAlgorithm', 'PolygonsZ'),
            QgsProcessing.TypeVectorPolygon
        ))

    def processAlgorithm(self, parameters, context, feedback):
        source = self.parameterAsSource(parameters, self.INPUT, context)
        if source is None:
            raise QgsProcessingException(self.invalidSourceError(parameters, self.INPUT))

        keep_fields = self.parameterAsBoolean(parameters, self.KEEP_FIELDS, context)
        z_threshold = self.parameterAsDouble(parameters, self.Z_THRESHOLD, context)
        attribute_field = self.parameterAsString(parameters, self.ATTRIBUTE_FIELD, context)

        fields = QgsFields()
        if keep_fields:
            fields = source.fields()

        (sink, dest_id) = self.parameterAsSink(parameters, self.OUTPUT, context,
                                               fields, QgsWkbTypes.PolygonZ, source.sourceCrs())

        if sink is None:
            raise QgsProcessingException(self.invalidSinkError(parameters, self.OUTPUT))

        feedback.pushInfo(QCoreApplication.translate('PolygonizeZAlgorithm', 'Collecting lines…'))
        features = source.getFeatures(QgsFeatureRequest().setNoAttributes())
        lines_list = [(f.geometry(), f[attribute_field] if attribute_field else None) for f in features if f.hasGeometry()]

        if feedback.isCanceled():
            return {}

        # Separate lines based on Z threshold and optional attribute
        feedback.pushInfo(QCoreApplication.translate('PolygonizeZAlgorithm', 'Checking Z-threshold and noding lines…'))
        lines_by_z_groups = self.group_lines_by_z(lines_list, z_threshold, attribute_field)

        feedback.pushInfo(QCoreApplication.translate('PolygonizeZAlgorithm', 'Polygonizing…'))
        polygon_count = 0

        for group in lines_by_z_groups:
            union_geometry = QgsGeometry.unaryUnion([g[0] for g in group])
            polygons = QgsGeometry.polygonize([union_geometry])

            if not polygons.isEmpty():
                collection = polygons.constGet()
                if isinstance(collection, QgsGeometryCollection):
                    for part in range(collection.numGeometries()):
                        geom = QgsGeometry(collection.geometryN(part).clone())

                        if QgsWkbTypes.hasZ(geom.wkbType()):
                            new_geom = geom
                        else:
                            new_geom = self.convert_to_3d(geom)

                        new_feature = QgsFeature()
                        new_feature.setGeometry(new_geom)

                        if not sink.addFeature(new_feature, QgsFeatureSink.FastInsert):
                            raise QgsProcessingException(QCoreApplication.translate('PolygonizeZAlgorithm', 'Error adding polygon feature to sink.'))

                        polygon_count += 1

        feedback.pushInfo(QCoreApplication.translate('PolygonizeZAlgorithm', f'Polygonized {polygon_count} polygons.'))

        return {self.OUTPUT: dest_id, self.NUM_POLYGONS: polygon_count}

    def group_lines_by_z(self, lines_list, z_threshold, attribute_field):
        """Groups lines where Z-values are within the threshold and optional attribute value matches."""
        groups = []
        for line, attr_value in lines_list:
            added = False
            for group in groups:
                if (not attribute_field or attr_value == group[0][1]) and self.is_within_z_threshold(line, group[0][0], z_threshold):
                    group.append((line, attr_value))
                    added = True
                    break
            if not added:
                groups.append([(line, attr_value)])
        return groups

    def is_within_z_threshold(self, line1, line2, z_threshold):
        """Checks if the Z-values of two lines are within the threshold."""
        z_values_line1 = [point.z() for point in line1.vertices()]
        z_values_line2 = [point.z() for point in line2.vertices()]

        for z1 in z_values_line1:
            for z2 in z_values_line2:
                if abs(z1 - z2) <= z_threshold:
                    return True
        return False

    def convert_to_3d(self, geom):
        """Helper function to convert geometry to 3D by adding a Z coordinate."""
        if geom.isMultipart():
            parts = geom.asMultiPolygon()
            new_parts = []
            for part in parts:
                new_part = []
                for ring in part:
                    new_ring = [QgsPoint(p.x(), p.y(), 0) for p in ring]  # Add Z value as 0
                    new_part.append(new_ring)
                new_parts.append(new_part)
            return QgsGeometry.fromMultiPolygonZ(new_parts)
        else:
            rings = geom.asPolygon()
            new_rings = []
            for ring in rings:
                new_ring = [QgsPoint(p.x(), p.y(), 0) for p in ring]  # Add Z value as 0
                new_rings.append(new_ring)
            return QgsGeometry.fromPolygonZ(new_rings)

    def createInstance(self):
        return PolygonizeZAlgorithm()
