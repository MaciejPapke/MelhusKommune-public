import * as THREE from "https://cdn.skypack.dev/three@0.129.0/build/three.module.js";
import { OrbitControls } from "https://cdn.skypack.dev/three@0.129.0/examples/jsm/controls/OrbitControls.js";
import { GLTFLoader } from "https://cdn.skypack.dev/three@0.129.0/examples/jsm/loaders/GLTFLoader.js";

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);

let object;
let controls;
const modelPath = 'models/eye/eye.gltf'; // Path to the 3D model

console.log(`Attempting to load model from: ${window.location.origin}/${modelPath}`);

const loader = new GLTFLoader();
loader.load(
    modelPath,
    function (gltf) {
        // If file is loaded, add it to the scene
        object = gltf.scene;
        scene.add(object);

        // Adjust the position and scale of the model if necessary
        object.position.set(0, 0, 0);
        object.scale.set(1, 1, 1);

        // Ensure the camera is positioned to view the model
        camera.position.set(0, 1, 5);
        camera.lookAt(object.position);

        console.log('Model loaded successfully');
    },
    function (xhr) {
        // While file is loading, log the progress
        console.log((xhr.loaded / xhr.total * 100) + '% loaded');
    },
    function (error) {
        // If there is an error, log it
        console.error('An error happened', error);
    }
);

const renderer = new THREE.WebGLRenderer({ alpha: true }); // Set alpha to true to make the background transparent
renderer.setSize(window.innerWidth, window.innerHeight);

document.getElementById("container3D").appendChild(renderer.domElement);

// Add orbit controls to allow user interaction
controls = new OrbitControls(camera, renderer.domElement);
controls.update();

camera.position.z = 5; // Set a default camera position

// Add lights to the scene
const topLight = new THREE.DirectionalLight(0xffffff, 1); // (color, intensity)
topLight.position.set(500, 500, 500); // top-left
topLight.castShadow = true;
scene.add(topLight);

const ambientLight = new THREE.AmbientLight(0x333333, 1); // (color, intensity)
scene.add(ambientLight);

function animate() {
    requestAnimationFrame(animate);
    controls.update();
    renderer.render(scene, camera);
}

window.addEventListener('resize', function () {
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight);
});

animate();