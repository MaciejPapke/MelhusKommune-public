"""
***************************************************************************
*                                                                         *
*   This program is free software; you can redistribute it and/or modify  *
*   it under the terms of the GNU General Public License as published by  *
*   the Free Software Foundation; either version 2 of the License, or     *
*   (at your option) any later version.                                   *
*                                                                         *
***************************************************************************
"""

from qgis.PyQt.QtCore import QCoreApplication
from qgis.core import (QgsProcessing,
                      QgsFeatureSink,
                      QgsProcessingException,
                      QgsProcessingAlgorithm,
                      QgsProcessingParameterFeatureSource,
                      QgsProcessingParameterFeatureSink,
                      QgsField)
from PyQt5.QtCore import QVariant
from qgis import processing


class ShortestDistancePointToLine(QgsProcessingAlgorithm):
    """
    This algorithm calculates the shortest distance from each point
    in a point layer to any line in a line layer.
    """

    INPUT_POINTS = 'INPUT_POINTS'
    INPUT_LINES = 'INPUT_LINES'
    OUTPUT = 'OUTPUT'

    def tr(self, string):
        return QCoreApplication.translate('Processing', string)

    def createInstance(self):
        return ShortestDistancePointToLine()

    def name(self):
        return 'shortestdistancepointtoline'

    def displayName(self):
        return self.tr('Shortest Distance - Point to Line')

    def group(self):
        return self.tr('Vector analysis')

    def groupId(self):
        return 'vectoranalysis'

    def shortHelpString(self):
        return self.tr("Calculates the shortest distance from each point to any line in the line layer")

    def initAlgorithm(self, config=None):
        self.addParameter(
            QgsProcessingParameterFeatureSource(
                self.INPUT_POINTS,
                self.tr('Input point layer'),
                [QgsProcessing.TypeVectorPoint]
            )
        )

        self.addParameter(
            QgsProcessingParameterFeatureSource(
                self.INPUT_LINES,
                self.tr('Input line layer'),
                [QgsProcessing.TypeVectorLine]
            )
        )

        self.addParameter(
            QgsProcessingParameterFeatureSink(
                self.OUTPUT,
                self.tr('Output layer')
            )
        )

    def processAlgorithm(self, parameters, context, feedback):
        point_source = self.parameterAsSource(parameters, self.INPUT_POINTS, context)
        line_source = self.parameterAsSource(parameters, self.INPUT_LINES, context)

        if point_source is None:
            raise QgsProcessingException(self.invalidSourceError(parameters, self.INPUT_POINTS))
        if line_source is None:
            raise QgsProcessingException(self.invalidSourceError(parameters, self.INPUT_LINES))

        # Add the distance field to the fields
        fields = point_source.fields()
        fields.append(QgsField("ShortestDist", QVariant.Double))

        (sink, dest_id) = self.parameterAsSink(
            parameters,
            self.OUTPUT,
            context,
            fields,
            point_source.wkbType(),
            point_source.sourceCrs()
        )

        if sink is None:
            raise QgsProcessingException(self.invalidSinkError(parameters, self.OUTPUT))

        total = 100.0 / point_source.featureCount() if point_source.featureCount() else 0
        points = point_source.getFeatures()

        for current, point_feature in enumerate(points):
            if feedback.isCanceled():
                break

            point_geom = point_feature.geometry()
            min_distance = float('inf')

            # Compare with each line
            for line_feature in line_source.getFeatures():
                line_geom = line_feature.geometry()
                distance = point_geom.distance(line_geom)
                if distance < min_distance:
                    min_distance = distance

            # Create new feature with all attributes plus distance
            new_feat = point_feature
            attrs = point_feature.attributes()
            attrs.append(min_distance)
            new_feat.setAttributes(attrs)
            
            sink.addFeature(new_feat, QgsFeatureSink.FastInsert)
            feedback.setProgress(int(current * total))

        return {self.OUTPUT: dest_id}
