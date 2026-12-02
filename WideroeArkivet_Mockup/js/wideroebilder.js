//_______________________________________________________________________________________________________________________
//
// Bakgrunnskart
//_______________________________________________________________________________________________________________________
//Variables
var baseZoom = 11;
var startingIndex = 0;
var SizeOfIcon = 120;
var BottomMargin = 10;
const map = L.map('map').setView([63.200, 10.30], baseZoom);
const layers = Object.values(providers);
const ctrl = L.control.iconLayers(layers).addTo(map);
var count = 0;
var backgroundOptionsVisibility = true;
var borderWidth = 2;
var borderColor = 'solid rgba(128, 128, 128, 0.5)';
var borderRadius = 5;
var borderRadiusBelt = borderRadius - borderWidth;
var boundaryStyle = {
    color: "#ff0000",  // Red color
    weight: 3,         // Thicker line
    opacity: 0.8,      // More opaque
    interactive: false // Make it non-interactive
};


//Functions
/**
 * Creates a button for a given map background layer and adds it to the control.
 *
 * @param {Object} layer - An object representing a map background layer. It has a `title` attribute representing the visible title of the layer.
 * @param {number} index - The index of the layer in the list of layers.
 * @param {boolean} visibilityState - The visibility state of the layer.
 * @returns {HTMLDivElement} A div element representing the button.
 */
function createLayerButton(layer, index, visibilityState) {
	var styleLeft = `${BottomMargin + index * (SizeOfIcon + 5)}px`;
	
	const parentDiv = document.createElement('div');
    parentDiv.style.position = 'fixed';
    parentDiv.style.left = styleLeft;
    parentDiv.style.width = `${SizeOfIcon}px`;
    parentDiv.style.height = `${SizeOfIcon}px`;
    parentDiv.style.bottom = `${BottomMargin}px`; // BottomMargin from the bottom of the page
    
    const button = document.createElement('button');
    button.style.backgroundImage = `url(${layer.icon})`;
    button.style.backgroundSize = 'cover';
    button.style.width = '100%';
    button.style.height = '100%';
    button.style.position = 'absolute';
    button.style.top = '0';
    button.style.left = '0';
	button.style.border = `${borderWidth}px ${borderColor}`;
	button.style.backgroundClip = 'padding-box';
	button.style.borderRadius = `${borderRadius}px`;
    
    const belt = document.createElement('div');
    belt.style.background = 'rgba(255, 255, 255, 0.6)';
	belt.style.width = `calc(100% - ${2 * borderWidth}px)`;
	belt.style.position = 'absolute';
    belt.style.bottom = `${borderWidth}px`; // Move the belt up by the width of the border
    belt.style.left = `${borderWidth}px`;
    belt.style.textAlign = 'center';
    belt.textContent = layer.title;
	belt.style.borderBottomLeftRadius = `${borderRadiusBelt}px`;
	belt.style.borderBottomRightRadius = `${borderRadiusBelt}px`;

	if (index === 0) {
		button.style.visibility = 'visible';
		belt.style.visibility = 'visible';
	} else if (visibilityState === false) {
		button.style.visibility = 'visible';
		belt.style.visibility = 'visible';
	} else if (visibilityState === true) {
		button.style.visibility = 'hidden';
		belt.style.visibility = 'hidden';
	}
    
	button.onclick = () => handleLayerButtonClick(layer);
    button.setAttribute('data-index', index); // Set a custom 'data-index' attribute
    layer.button = button; // Store a reference to the button in the layer object
    
	parentDiv.appendChild(button);
	parentDiv.appendChild(belt);
	
	return parentDiv;
}


/**
 * Handles a click event on a map background layer button.
 * 
 * @param {Object} layer - An object representing a map background layer.
 */
function handleLayerButtonClick(layer) {
	if (layer.selected) {
        layers.forEach((l) => {
            if (l !== layer) {
                l.selected = false;
            }
        });
    } else {
        layers.forEach((l) => {
            l.selected = false;
            map.removeLayer(l.layer);
        });
        layer.selected = true;
        map.addLayer(layer.layer);
		layer.button.setAttribute('data-index', '0');
    }
    updateUI();
}


/**
 * Updates the user interface to reflect the current state of the map background layers.
 * 
 * @param {Object} ctrl - An object representing the control that contains the map background layer buttons.
 * @param {Array<Object>} layers - An array of objects representing the map background layers.
 * @param {boolean} backgroundOptionsVisibility - The visibility state of the background options.
 */
function updateUI() {
    const container = ctrl.getContainer();
    container.innerHTML = '';
    const selectedLayer = layers.find((layer) => layer.selected);
	if (selectedLayer) {
		container.appendChild(createLayerButton(selectedLayer, 0));
    }
	layers.filter(layer => !layer.selected).forEach((layer, index) => container.appendChild(createLayerButton(layer, index + 1, backgroundOptionsVisibility)));
	if (backgroundOptionsVisibility === false) {
		backgroundOptionsVisibility = true;
	} else if (backgroundOptionsVisibility === true) {
		backgroundOptionsVisibility = false;
	}
}


/**
 * Adds a boundary layer from GeoJSON data to the map
 * @param {string} url - The URL of the GeoJSON file
 * @param {string} name - The name of the layer to appear in the layer control
 * @param {Object} style - The style object for the boundary
 */
function addBoundaryLayer(url, name, style) {
    var request = new XMLHttpRequest();
    request.open('GET', url, false);  // `false` makes the request synchronous
    request.send(null);

    console.log('Loading boundary file:', url);
    console.log('Response status:', request.status);
    console.log('Response type:', request.getResponseHeader('Content-Type'));

    if (request.status === 200) {
        try {
            var data = JSON.parse(request.responseText);
            console.log('Boundary data loaded successfully:', data);
            
            L.geoJSON(data, {
                style: style,
                interactive: false
            }).addTo(map);
        } catch (e) {
            console.error('Error parsing boundary GeoJSON:', e);
            console.log('Response text:', request.responseText.substring(0, 200)); // Show first 200 chars of response
        }
    } else {
        console.error('Failed to load boundary file. Status:', request.status);
        console.log('Response text:', request.responseText);
    }
}


//Code
map.addLayer(layers[startingIndex].layer); 
layers[startingIndex].selected = true; 
layers.forEach((layer, index) => {
	if (index !== startingIndex) {
		layer.selected = false;
	}
});
updateUI();
L.control.fullscreen().addTo(map);


//_______________________________________________________________________________________________________________________
//
// GeoJson Points and LayerControl
//_______________________________________________________________________________________________________________________
//Variables - Punkter
var OffsetIcon = -10;
var OffsetMiddleIcon = -20;
var IconSize = [27.33, 40];
var BWIconUrl = './ionicons/location_bw2x.png';
var FIconUrl = './ionicons/location_c2x.png';
var GIconSize = [30, 45];
var GIconUrl = './ionicons/location_g2x.png';
var JBIconUrl = './ionicons/jernbane.png';
var SKIconUrl = './ionicons/skole.png';
var DroneIconUrl = './ionicons/drone.png';
var GISIconUrl = './ionicons/gis.png';


//Variables - LayerControl
var overlayIcons = {};
var layersToLoad = 8; // Change this to the number of layers you have


//Functions
/**
 * Creates an icon for use with the Leaflet.js library.
 *
 * @param {string} iconUrl - The URL to the image that will be used as the icon.
 * @param {string} iconRetinaUrl - The URL to the image that will be used as the icon on retina displays.
 * @param {Array<number>} iconSize - An array of two numbers representing the width and height of the icon in pixels.
 * @param {number} offset - A number that will be used to adjust the position of the popup that appears when the icon is clicked.
 * @returns {L.icon} A Leaflet.js object representing an icon.
 */
function createIcon(iconUrl, iconRetinaUrl, iconSize, offset) {
    return L.icon({
        iconUrl: iconUrl,
        iconRetinaUrl: iconRetinaUrl,
        iconSize: iconSize,
        iconAnchor: [iconSize[0] / 2, iconSize[1] / 2],
        popupAnchor: [0, -iconSize[1] / 2 + offset]
    });
}


/**
 * Creates a popup on a given map layer with the properties of a feature.
 *
 * @param {Object} feature - An object that represents a geographical feature. It has a `properties` attribute which is an object containing properties of the feature.
 * @param {L.Layer} layer - A Leaflet layer object on which the popup will be bound.
 */
function visPopup(feature, layer) {
	var string = "";
	for (var k in feature.properties) {
		string += k + " - " + feature.properties[k] + "<br>"
	}
	layer.bindPopup(string, {maxWidth: 700});
};


/**
 * Adjusts the size of an icon based on the zoom level of the map.
 */
function adjustIconSizeOnZoom(map, marker, newIcon, originalIconSize, minSize, maxSize, minZoom, maxZoom, baseZoom) {
    map.on('zoomend', function() {
        var currentZoom = map.getZoom();
        var zoomRatio;

        if (currentZoom >= baseZoom && currentZoom <= maxZoom) {
            zoomRatio = (currentZoom - baseZoom) / (maxZoom - baseZoom);
        } else if (currentZoom < baseZoom && currentZoom >= minZoom) {
            // Prevents icon size increase when zooming out by ensuring zoomRatio does not increase
            zoomRatio = Math.max((currentZoom - baseZoom) / (minZoom - baseZoom), 0);
        } else if (currentZoom < minZoom) {
            zoomRatio = 0; // Ensures icons do not grow when zooming out beyond minZoom
        } else {
            zoomRatio = 1; // Ensures icons do not shrink when zooming in beyond maxZoom
        }

        zoomRatio = Math.max(Math.min(zoomRatio, 1), 0); // Clamp zoomRatio between 0 and 1

        var newIconWidth = originalIconSize[0] * zoomRatio;
        var newIconHeight = originalIconSize[1] * zoomRatio;

        newIconWidth = Math.min(Math.max(newIconWidth, minSize[0]), maxSize[0]);
        newIconHeight = Math.min(Math.max(newIconHeight, minSize[1]), maxSize[1]);

        var aspectRatio = originalIconSize[0] / originalIconSize[1];
        if (newIconWidth / newIconHeight > aspectRatio) {
            newIconWidth = newIconHeight * aspectRatio;
        } else {
            newIconHeight = newIconWidth / aspectRatio;
        }

        var newIconSize = [newIconWidth, newIconHeight];
        newIcon.options.iconSize = newIconSize;
        newIcon.options.iconAnchor = [newIconSize[0] / 2, newIconSize[1] / 2];
        marker.setIcon(newIcon);
    });
}

/**
 * Creates Melhus logo and title on top of layerControl (visibility layer box).
 */
function createTitleDiv() {
    var layerControlElement = document.querySelector('.leaflet-control-layers');
    layerControlElement.style.position = 'relative'; // Make the layer control box a positioning context
    var titleDiv = document.createElement('div');
    titleDiv.textContent = 'Kartlag';
    titleDiv.style.fontWeight = 'bold';
    titleDiv.style.textAlign = 'center';
    titleDiv.style.fontSize = '16px';
    titleDiv.style.padding = '14px'; // Adjust padding as needed
    titleDiv.style.paddingLeft = '20px'; // Add some padding to the left to make room for the logo
    titleDiv.style.position = 'absolute'; // Position the title box absolutely
    titleDiv.style.top = '-2px'; // Move the title box up
    titleDiv.style.left = '-2px'; // Move the title box left
    titleDiv.style.width = 'calc(100% + 4px)'; // Make the title box wider than the layer control box
    titleDiv.style.border = 'none'; // Add thin gray border
    titleDiv.style.boxSizing = 'border-box'; // Include padding and border in width
    titleDiv.style.backgroundImage = "url('./ionicons/logo.png')"; // Add your logo
    titleDiv.style.backgroundPosition = '12px 12px'; // Position the logo to the left
    titleDiv.style.backgroundRepeat = 'no-repeat'; // Do not repeat the logo
    titleDiv.style.backgroundSize = '26px 32px'; // Set the size of the logo
    layerControlElement.insertBefore(titleDiv, layerControlElement.firstChild);
	layerControlElement.style.backgroundColor = 'rgba(255, 255, 255, 1)'; // white background with 100% opacity

    var hr = document.createElement('hr');
    hr.style.borderBottom = '1px solid lightgray';
    hr.style.marginBottom = '8px'; // Adjust this value to move the line up
    hr.style.marginTop = '40px'; // Adjust this value to move the line down
    layerControlElement.insertBefore(hr, layerControlElement.firstChild.nextSibling);

}


/** 
 * Customizes the checkboxes in the layer control to use custom icons.
 */
function customizeCheckboxes() {
    var checkboxes = document.querySelectorAll('.leaflet-control-layers-selector');
    for (var i = 0; i < checkboxes.length; i++) {
        (function() {
            var checkbox = checkboxes[i];
            checkbox.style.display = 'none'; // Hide the original checkbox

            // Create a wrapper div
            var wrapper = document.createElement('div');
            wrapper.style.display = 'flex';
            wrapper.style.alignItems = 'center';

            // Create a new span element to act as our custom checkbox
            var span = document.createElement('span');
            span.style.display = 'inline-block';
            span.style.width = '10px';
            span.style.height = '10px';
            span.style.background = 'white';
            span.style.position = 'relative';
            span.style.border = '2px solid black'; // Add a black border
            span.style.verticalAlign = 'middle'; // Align the checkbox with the text
            span.style.marginRight = '5px'; // Add some space between the checkbox and the text
            span.style.marginLeft = '5px'; // Add some space between the checkbox and the text
            span.style.top = '-1px'; // Adjust the vertical position of the checkbox

            // Create a new span element to act as the checkmark
            var checkmark = document.createElement('span');
            checkmark.style.position = 'absolute';
            checkmark.style.top = '-4px';
            checkmark.style.left = '3px';
            checkmark.style.width = '6px';
            checkmark.style.height = '10px';
            checkmark.style.border = 'solid black';
            checkmark.style.borderWidth = '0 2px 2px 0';
            checkmark.style.transform = 'rotate(45deg)';
            checkmark.style.display = checkbox.checked ? 'block' : 'none'; // Set initial display based on checkbox state
            checkmark.style.verticalAlign = 'middle'; // Align the checkbox with the text

            // Add the checkmark to the custom checkbox
            span.appendChild(checkmark);
            // Add the custom checkbox to the wrapper
            wrapper.appendChild(span);
            // Add the original checkbox to the wrapper
            wrapper.appendChild(checkbox.nextSibling);
            // Add the wrapper as a sibling to the original checkbox
            checkbox.parentNode.insertBefore(wrapper, checkbox.nextSibling);
            // Only create the hr element if this is not the last iteration
            if (i < checkboxes.length - 1) {
                var hr = document.createElement('hr');
                hr.style.borderBottom = '1px solid lightgray';
                checkbox.parentNode.insertBefore(hr, wrapper.nextSibling);
            }
            // Update the checkmark's display when the checkbox's state changes
            checkbox.addEventListener('change', function() {
                if (this.checked) {
                    checkmark.style.display = 'block';
                } else {
                    checkmark.style.display = 'none';
                }
            });
        })();
    }
}


/**
 * Adds a layer control (layer visibility checkbox) to the map with data from a given URL and binds a popup to each feature.
 *
 * @param {string} url - The URL from which to fetch the GeoJSON data.
 * @param {string} name - The name of the layer.
 * @param {L.icon} icon - The icon to use for each feature in the layer.
 */
function addLayer(url, name, icon) {
    var request = new XMLHttpRequest();
    request.open('GET', url, false);  // `false` makes the request synchronous
    request.send(null);

    if (request.status === 200) {
        var data = JSON.parse(request.responseText);

        var dataLayer = L.geoJson(data, {
            pointToLayer: function (feature, latlng) {
                var originalIconSize = [icon.options.iconSize[0], icon.options.iconSize[1]];
                var originalIconAnchor = [icon.options.iconAnchor[0], icon.options.iconAnchor[1]];

                var newIcon = L.icon({
                    iconUrl: icon.options.iconUrl,
                    iconRetinaUrl: icon.options.iconRetinaUrl,
                    iconSize: [originalIconSize[0] / 2, originalIconSize[1] / 2],
                    iconAnchor: [originalIconAnchor[0] / 2, originalIconAnchor[1] / 2],
                    popupAnchor: icon.options.popupAnchor
                });

                var marker = L.marker(latlng, {icon: newIcon});
                var minZoom = 5; // Change this to your minimum zoom level
                var minSize = [10, 10]; // Change this to your minimum icon size
                var maxZoom = 15; // Change this to your maximum zoom level
                var maxSize = [100, 100]; // Change this to your maximum icon size
                adjustIconSizeOnZoom(map, marker, newIcon, originalIconSize, minSize, maxSize, minZoom, maxZoom, baseZoom);
                return marker;
            },
            onEachFeature: visPopup,
            style: function(feature) { return feature.properties; }
        }).addTo(map);

        overlayIcons[name] = dataLayer;

        layersToLoad--;
        if (layersToLoad === 0) {
            L.control.layers(null, overlayIcons, {collapsed: false, sortLayers: false}).addTo(map);

            setTimeout(function() {
                createTitleDiv();
                customizeCheckboxes();

                //document.querySelector('.leaflet-control-layers-overlays').style.marginTop = '50px';
                document.querySelector('.leaflet-control-layers-overlays').querySelectorAll('label').forEach(function(label) {
                    label.style.backgroundRepeat = "no-repeat";
                    label.style.backgroundSize = "10px 10px";
                    label.style.fontWeight = "bold"; // Make the text bold
                    label.style.marginBottom = "10px"; // Add space between layers
                });
            }, 1000);
        }
    }
}


// Function to add GeoRasterLayer for ortofoto TIFF map
// function addOrtofotoLayer(url, name) {
//     fetch(url)
//         .then(response => response.arrayBuffer())
//         .then(arrayBuffer => {
//             parseGeoraster(arrayBuffer).then(georaster => {
//                 console.log("georaster:", georaster);

//                 var ortofotoLayer = new GeoRasterLayer({
//                     georaster: georaster,
//                     opacity: 1,
//                     resolution: 256, // optional parameter for adjusting display resolution
//                     zIndex: 10 // Lower z-index
//                 });
                
//                 overlayIcons[name] = ortofotoLayer;

//                 layersToLoad--;
//                 if (layersToLoad === 0) {
//                     L.control.layers(null, overlayIcons, {collapsed: false, sortLayers: false}).addTo(map);

//                     setTimeout(function() {
//                         createTitleDiv();
//                         customizeCheckboxes();

//                         //document.querySelector('.leaflet-control-layers-overlays').style.marginTop = '50px';
//                         document.querySelector('.leaflet-control-layers-overlays').querySelectorAll('label').forEach(function(label) {
//                             label.style.backgroundRepeat = "no-repeat";
//                             label.style.backgroundSize = "10px 10px";
//                             label.style.fontWeight = "bold"; // Make the text bold
//                             label.style.marginBottom = "10px"; // Add space between layers
//                         });
//                     }, 1000);
//                 }

//                 if (ortofotoLayer.getBounds().isValid()) {
//                     ortofotoLayer.addTo(map);
//                     map.fitBounds(ortofotoLayer.getBounds());
//                 } else {
//                     console.error("Invalid bounds:", ortofotoLayer.getBounds());
//                 }

//             }).catch(error => {
//                 console.error("Error parsing GeoRaster:", error);
//             });
//         }).catch(error => {
//             console.error("Error fetching GeoRaster:", error);
//         });
// }

//Code - ran after jQuery function ($) checks that document is .ready
$(document).ready(function() {
    addBoundaryLayer('js/KommuneGrense.geojson', 'Kommune Grense', boundaryStyle);
    var BWIcon = createIcon(BWIconUrl, BWIconUrl, IconSize, OffsetIcon);
	var FIcon = createIcon(FIconUrl, FIconUrl, IconSize, OffsetIcon);
	var GIcon = createIcon(GIconUrl, GIconUrl, GIconSize, OffsetMiddleIcon);
	var JBIcon = createIcon(JBIconUrl, JBIconUrl, IconSize, OffsetMiddleIcon);
	var SKIcon = createIcon(SKIconUrl, SKIconUrl, IconSize, OffsetIcon);
	//var DroneIcon = createIcon(DroneIconUrl, DroneIconUrl, GIconSize, OffsetMiddleIcon);
    addLayer("5028Wideroe.js", "Farge Bilder", FIcon);
    addLayer("5028WideroeBW.js", "Svart-Hvit Bilder", BWIcon);
    addLayer("5028WideroeJernbane.js", "Jernbane Stasjoner", JBIcon);
    addLayer("5028WideroeGamleSkole.js", "Gamle Skoler", SKIcon);
	addLayer("5028WideroeG.js", "3D Modeller", GIcon);
    //addLayer("5028WideroeDrone.js", "360° Dronebilder", DroneIcon);
    // addOrtofotoLayer('bilder/Ortofoto/Lykkjvegen-11102024-orthophoto.tif', 'Ler Ortofoto');
    // addOrtofotoLayer('bilder/Ortofoto/20241101_bagoya_ortofoto.tif', 'Bagoya Ortofoto');
    // addOrtofotoLayer('bilder/Ortofoto/20241118_veg_ortofoto.tif', 'Veg Ortofoto');
});