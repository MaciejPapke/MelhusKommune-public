(function(factory) {
    if (typeof module !== 'undefined' && module.exports) {
        module.exports = factory(require('leaflet'));
    } else {
        window.providers = factory(window.L);
    }
})(function(L) {
    var providers = {};

     providers['Kartverket - Topografisk'] = {
        title: 'Topografisk',
        icon: 'icons/topografisk.png',
        layer: L.tileLayer('https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png', {
            maxZoom: 17,
            attribution: 'Map data: &copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors, <a href="http://viewfinderpanoramas.org">SRTM</a> | Map style: &copy; <a href="https://opentopomap.org">OpenTopoMap</a> (<a href="https://creativecommons.org/licenses/by-sa/3.0/">CC-BY-SA</a>)'
        })
    };

    // providers['Kartverket - Graatone'] = {
    //     title: 'Gråtone',
    //     icon: 'icons/gratone.png',
    //     layer: L.tileLayer.wms('https://openwms.statkart.no/skwms1/wms.kartdata3graatone?', {
    //         layers: 'Kartdata3graatone',
    //         format: 'image/png',
    //         transparent: true,
    //         version: '1.3.0',
    //         maxZoom: 19,
    //         attribution: '&copy; <a href="http://www.kartverket.no">Kartverket</a>'
    //     })
    // };

    providers['Geonorge Ortofoto WMS'] = {
        title: 'Ortofoto',
        icon: 'icons/ortofoto.png',
        layer: L.tileLayer.wms('https://wms.geonorge.no/skwms1/wms.nib?', {
            layers: 'ortofoto',
            format: 'image/png',
            maxZoom: 19,
            attribution: '&copy; <a href="http://www.kartverket.no">Kartverket</a>'
        })
    };
    
    return providers;
});