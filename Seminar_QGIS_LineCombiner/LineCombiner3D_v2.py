from qgis.core import (
    QgsProcessingAlgorithm, QgsProcessingParameterFeatureSource,
    QgsProcessingParameterNumber, QgsProcessingParameterFeatureSink,
    QgsProcessingParameterField, QgsFeature, QgsGeometry, QgsWkbTypes,
    QgsPoint, QgsProcessingException, QgsProcessing, QgsFeatureSink
)
from qgis.PyQt.QtCore import QCoreApplication

class JoinLinesWithZThreshold(QgsProcessingAlgorithm):
    INPUT = 'INPUT'
    Z_THRESHOLD = 'Z_THRESHOLD'
    ATTRIBUTE_FIELD = 'ATTRIBUTE_FIELD'
    OUTPUT = 'OUTPUT'
    
    def initAlgorithm(self, config=None):
        self.addParameter(
            QgsProcessingParameterFeatureSource(
                self.INPUT,
                'Input line layer',
                [QgsProcessing.TypeVectorLine]
            )
        )
        
        self.addParameter(
            QgsProcessingParameterNumber(
                self.Z_THRESHOLD,
                'Z threshold for joining',
                type=QgsProcessingParameterNumber.Double,
                defaultValue=0.75
            )
        )
        
        self.addParameter(
            QgsProcessingParameterField(
                self.ATTRIBUTE_FIELD,
                'Attribute Field to match (optional)',
                parentLayerParameterName=self.INPUT,
                type=QgsProcessingParameterField.Numeric,
                optional=True
            )
        )
        
        self.addParameter(
            QgsProcessingParameterFeatureSink(
                self.OUTPUT,
                'Joined lines layer',
                QgsProcessing.TypeVectorLine
            )
        )

    def processAlgorithm(self, parameters, context, feedback):
        source = self.parameterAsSource(parameters, self.INPUT, context)
        z_threshold = self.parameterAsDouble(parameters, self.Z_THRESHOLD, context)
        attribute_field = self.parameterAsString(parameters, self.ATTRIBUTE_FIELD, context)

        if source is None:
            raise QgsProcessingException('Invalid input layer')
        
        fields = source.fields()
        (sink, dest_id) = self.parameterAsSink(
            parameters, self.OUTPUT, context,
            fields, QgsWkbTypes.MultiLineStringZ, source.sourceCrs()
        )
        
        if sink is None:
            raise QgsProcessingException('Error creating sink for output')

        features = list(source.getFeatures())
        clusters = []
        feedback.pushInfo(f"Total features to process: {len(features)}")

        # Group features into clusters with matching attribute values and Z threshold
        for feature in features:
            geom1 = feature.geometry()
            if geom1.isMultipart() and geom1.wkbType() == QgsWkbTypes.MultiLineStringZ:
                geom1 = geom1.mergeLines()
            
            added_to_cluster = False
            for cluster in clusters:
                # Check if feature should be added to an existing cluster
                if (not attribute_field or feature[attribute_field] == cluster[0][attribute_field]) \
                        and self.feature_touches_cluster(feature, cluster, z_threshold, feedback):
                    cluster.append(feature)
                    added_to_cluster = True
                    break
            
            if not added_to_cluster:
                clusters.append([feature])
        
        feedback.pushInfo(f"Number of clusters found: {len(clusters)}")
        
        # Merge features within each cluster
        for cluster in clusters:
            if len(cluster) > 1:
                merged_geom = cluster[0].geometry()
                for feature in cluster[1:]:
                    merged_geom = merged_geom.combine(feature.geometry())
                
                new_feature = QgsFeature()
                new_feature.setGeometry(merged_geom)
                new_feature.setAttributes(cluster[0].attributes())
                if not sink.addFeature(new_feature, QgsFeatureSink.FastInsert):
                    raise QgsProcessingException('Error adding joined feature to sink.')
            else:
                if not sink.addFeature(cluster[0], QgsFeatureSink.FastInsert):
                    raise QgsProcessingException('Error adding original feature to sink.')

        feedback.pushInfo("All features processed and joined where appropriate.")
        
        return {self.OUTPUT: dest_id}

    def feature_touches_cluster(self, feature, cluster, z_threshold, feedback):
        geom1 = feature.geometry()
        for clustered_feature in cluster:
            geom2 = clustered_feature.geometry()
            if geom1.touches(geom2) and self.check_z_threshold(geom1, geom2, z_threshold, feedback):
                return True
        return False

    def check_z_threshold(self, geom1, geom2, z_threshold, feedback):
        feedback.pushInfo(f"Geometry 1: {geom1.asWkt()}")
        feedback.pushInfo(f"Geometry 2: {geom2.asWkt()}")

        if geom1.wkbType() != QgsWkbTypes.MultiLineStringZ or geom2.wkbType() != QgsWkbTypes.MultiLineStringZ:
            feedback.pushInfo("One or both geometries are not MultiLineStringZ.")
            return False

        # Check if geometries touch, using endpoint proximity as a criteria for joining
        if geom1.touches(geom2):
            # Retrieve the closest points on each geometry (endpoints or nearest vertices)
            closest_point_geom1 = geom1.vertexAt(geom1.constGet().nCoordinates() - 1)  # Last point of geom1
            closest_point_geom2 = geom2.vertexAt(0)  # First point of geom2

            # Ensure both closest points are valid QgsPoint objects
            if isinstance(closest_point_geom1, QgsPoint) and isinstance(closest_point_geom2, QgsPoint):
                z1 = closest_point_geom1.z()
                z2 = closest_point_geom2.z()
                
                z_difference = abs(z1 - z2)
                feedback.pushInfo(f"Z-difference at touching endpoints: {z_difference}, Threshold: {z_threshold}")
                
                return z_difference <= z_threshold
            else:
                feedback.pushInfo("Touching points are not valid QgsPoint objects.")
                return False

        # If no touching points were found, attempt a real intersection
        intersection_geom = geom1.intersection(geom2)
        
        if intersection_geom.isEmpty() or not intersection_geom.isMultipart():
            feedback.pushInfo("Geometries do not intersect or intersection is not a point.")
            return False

        # Assuming intersection is a point for line geometries
        intersection_points = intersection_geom.asMultiPoint()
        if len(intersection_points) == 0:
            feedback.pushInfo("Intersection geometry does not contain any points.")
            return False

        intersection_point = intersection_points[0]
        if not isinstance(intersection_point, QgsPoint):
            feedback.pushInfo("Intersection is not a valid QgsPoint.")
            return False

        # Extract Z value from the intersection point
        z_intersection = intersection_point.z()

        # Find Z values near the endpoints of both geometries closest to the intersection
        closest_point_geom1 = geom1.closestVertex(intersection_point)
        closest_point_geom2 = geom2.closestVertex(intersection_point)

        if not closest_point_geom1.isValid() or not closest_point_geom2.isValid():
            feedback.pushInfo("Could not find valid closest points on one or both geometries.")
            return False

        z1 = closest_point_geom1.point().z()
        z2 = closest_point_geom2.point().z()
        
        z_difference = abs(z1 - z2)
        feedback.pushInfo(f"Z-difference at intersection: {z_difference}, Threshold: {z_threshold}")

        return z_difference <= z_threshold

    def name(self):
        return 'join_lines_with_z_threshold'
    
    def displayName(self):
        return QCoreApplication.translate('JoinLinesWithZThreshold', 'Join Lines with Z Threshold')

    def group(self):
        return QCoreApplication.translate('JoinLinesWithZThreshold', 'Vector geometry')
    
    def groupId(self):
        return 'vectorgeometry'

    def createInstance(self):
        return JoinLinesWithZThreshold()
