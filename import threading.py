import threading
import webbrowser

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


# ============================================================
# CROWNFALL — THE SHATTERED DOMINION
# Browser-Based Medieval RPG Prototype
# ============================================================

PROJECT_DIRECTORY = Path(__file__).resolve().parent

GAME_DIRECTORY = PROJECT_DIRECTORY / "game"

GAME_DIRECTORY.mkdir(exist_ok=True)

HTML_FILE = GAME_DIRECTORY / "index.html"


# ============================================================
# GAME CLIENT
# ============================================================

GAME_HTML = r"""
<!DOCTYPE html>
<html lang="en">

<head>

    <meta charset="UTF-8">

    <meta
        name="viewport"
        content="width=device-width, initial-scale=1.0"
    >

    <title>Crownfall - The Shattered Dominion</title>

    <script src="https://cdn.babylonjs.com/babylon.js"></script>

    <style>

        * {
            box-sizing: border-box;
        }

        html, body {
            width: 100%;
            height: 100%;
            margin: 0;
            padding: 0;
            overflow: hidden;
            background: #080b10;
            font-family: Georgia, serif;
            color: #e5dcc4;
        }

        #renderCanvas {
            width: 100%;
            height: 100%;
            display: block;
            outline: none;
            touch-action: none;
        }

        #title {
            position: fixed;
            top: 25px;
            left: 30px;
            pointer-events: none;
            text-shadow: 2px 2px 8px black;
        }

        #title h1 {
            margin: 0;
            font-size: 31px;
            font-weight: normal;
            letter-spacing: 8px;
            color: #d8bc79;
        }

        #title p {
            font-size: 11px;
            letter-spacing: 4px;
        }

        #stats {
            position: fixed;
            right: 20px;
            top: 20px;
            padding: 15px;
            background: rgba(8, 12, 16, 0.70);
            border: 1px solid #756244;
            font-family: monospace;
            font-size: 13px;
            line-height: 1.7;
            pointer-events: none;
        }

        #playerHUD {
            position: fixed;
            left: 30px;
            bottom: 35px;
            width: 270px;
            padding: 17px;
            background: rgba(8, 10, 14, 0.72);
            border: 1px solid #756244;
            pointer-events: none;
        }

        .bar {
            height: 13px;
            width: 100%;
            background: #17191b;
            border: 1px solid #76664a;
            margin: 7px 0 12px 0;
        }

        .label {
            font-size: 11px;
            letter-spacing: 2px;
        }

        #health {
            height: 100%;
            width: 100%;
            background: linear-gradient(
                90deg,
                #6c151a,
                #dc4b42
            );
        }

        #stamina {
            height: 100%;
            width: 100%;
            background: linear-gradient(
                90deg,
                #285529,
                #9dc45a
            );
        }

        #quest {
            position: fixed;
            right: 25px;
            top: 180px;
            width: 275px;
            padding: 18px;
            background: rgba(9, 12, 16, 0.70);
            border-left: 3px solid #b99b58;
            pointer-events: none;
        }

        #quest h3 {
            color: #d8bc79;
            margin: 0 0 12px 0;
            font-weight: normal;
            letter-spacing: 2px;
        }

        #questText {
            font-size: 14px;
            line-height: 1.6;
        }

        #controls {
            position: fixed;
            right: 25px;
            bottom: 30px;
            padding: 15px;
            background: rgba(8, 12, 16, 0.68);
            border: 1px solid #756244;
            font-size: 12px;
            line-height: 1.8;
            pointer-events: none;
        }

        #prompt {
            position: fixed;
            bottom: 135px;
            left: 50%;
            transform: translateX(-50%);
            padding: 12px 25px;
            font-size: 17px;
            background: rgba(0, 0, 0, 0.8);
            border: 1px solid #b99b58;
            display: none;
            pointer-events: none;
        }

        #message {
            position: fixed;
            top: 22%;
            width: 100%;
            text-align: center;
            font-size: 23px;
            color: #f0d59b;
            text-shadow: 2px 2px 6px black;
            pointer-events: none;
        }

        #dialogue {
            position: fixed;
            bottom: 10%;
            left: 50%;
            transform: translateX(-50%);
            width: min(650px, 90vw);
            padding: 28px;
            background: rgba(10, 12, 16, 0.96);
            border: 1px solid #b99b58;
            display: none;
            z-index: 5;
        }

        #dialogue h2 {
            color: #d8bc79;
            font-weight: normal;
            margin-top: 0;
        }

        #dialogue p {
            line-height: 1.6;
        }

        button {
            display: block;
            width: 100%;
            margin: 10px 0;
            padding: 12px;
            background: #20262a;
            color: #e5dcc4;
            border: 1px solid #756244;
            cursor: pointer;
            font-family: Georgia, serif;
            font-size: 15px;
        }

        button:hover {
            background: #55452d;
        }

        #loading {
            position: fixed;
            inset: 0;
            background: #080b10;
            display: flex;
            justify-content: center;
            align-items: center;
            flex-direction: column;
            z-index: 20;
            text-align: center;
        }

        #loading h1 {
            font-weight: normal;
            color: #d8bc79;
            font-size: 44px;
            letter-spacing: 12px;
        }

        #loading p {
            letter-spacing: 3px;
            color: #a89978;
        }

    </style>

</head>

<body>

    <canvas id="renderCanvas"></canvas>

    <div id="loading">
        <h1>CROWNFALL</h1>
        <p id="loadingText">ENTERING THE SHATTERED DOMINION...</p>
    </div>

    <div id="title">
        <h1>CROWNFALL</h1>
        <p>THE SHATTERED DOMINION</p>
        <p>GLACIERWATCH VALLEY</p>
    </div>

    <div id="stats"></div>

    <div id="playerHUD">

        <div class="label">HEALTH</div>

        <div class="bar">
            <div id="health"></div>
        </div>

        <div class="label">HORSE STAMINA</div>

        <div class="bar">
            <div id="stamina"></div>
        </div>

        <div id="inventory"></div>

    </div>

    <div id="quest">

        <h3>QUEST LOG</h3>

        <div id="questText">

            THE PRICE OF LOYALTY
            <br><br>
            Find Edric near the road ahead.
            Look for the golden marker.

        </div>

    </div>

    <div id="controls">

        W / S — Move / Reverse<br>
        A / D — Turn<br>
        SHIFT — Gallop<br>
        SPACE — Jump<br>
        E — Interact / Gather<br>
        F — Sword Attack<br>
        P — Save Game<br>
        L — Load Game<br>
        R — Return to Starting Area

    </div>

    <div id="prompt"></div>

    <div id="message"></div>

    <div id="dialogue">

        <h2>Edric the Blacksmith</h2>

        <p>
            The soldiers of the northern garrison have taken
            our winter supplies. My family will starve without
            them. Will you help us, knight?
        </p>

        <button onclick="chooseQuest(1)">
            I will help the villagers.
        </button>

        <button onclick="chooseQuest(2)">
            My loyalty belongs to the crown.
        </button>

        <button onclick="closeDialogue()">
            I need time to consider.
        </button>

    </div>


<script>

"use strict";

const loadingText = document.getElementById("loadingText");

window.addEventListener("error", event => {
    loadingText.textContent =
        "Initialization error: " + event.message;
});

if (typeof BABYLON === "undefined") {
    loadingText.textContent =
        "Babylon.js could not load. Check your internet connection.";
    throw new Error("Babylon.js unavailable");
}


// ============================================================
// ENGINE
// ============================================================

const canvas = document.getElementById("renderCanvas");

const engine = new BABYLON.Engine(
    canvas,
    true,
    {
        preserveDrawingBuffer: false,
        stencil: true
    }
);

const scene = new BABYLON.Scene(engine);

scene.clearColor = new BABYLON.Color4(
    0.51,
    0.61,
    0.69,
    1
);


// ============================================================
// HELPER FUNCTIONS
// ============================================================

const V3 = BABYLON.Vector3;

let randomSeed = 827194;

function random() {
    randomSeed = (
        Math.imul(randomSeed, 1664525) + 1013904223
    ) >>> 0;

    return randomSeed / 4294967296;
}

function clamp(value, min, max) {
    return Math.max(min, Math.min(max, value));
}

function smoothstep(min, max, value) {

    const t = clamp(
        (value - min) / (max - min),
        0,
        1
    );

    return t * t * (3 - 2 * t);
}

function distance2D(a, b) {
    return Math.hypot(
        a.x - b.x,
        a.z - b.z
    );
}

function createMaterial(name, r, g, b) {

    const material =
        new BABYLON.StandardMaterial(name, scene);

    material.diffuseColor =
        new BABYLON.Color3(r, g, b);

    material.specularColor =
        new BABYLON.Color3(0.05, 0.05, 0.05);

    return material;
}


// ============================================================
// MATERIALS
// ============================================================

const stoneMaterial =
    createMaterial("stone", 0.42, 0.43, 0.44);

const roofMaterial =
    createMaterial("roof", 0.12, 0.15, 0.18);

const woodMaterial =
    createMaterial("wood", 0.25, 0.13, 0.06);

const horseMaterial =
    createMaterial("horse", 0.25, 0.105, 0.045);

const leatherMaterial =
    createMaterial("leather", 0.10, 0.055, 0.03);

const armorMaterial =
    createMaterial("armor", 0.48, 0.51, 0.54);

armorMaterial.specularColor =
    new BABYLON.Color3(0.65, 0.68, 0.70);

armorMaterial.specularPower = 64;

const redMaterial =
    createMaterial("crimson", 0.38, 0.035, 0.05);

const goldMaterial =
    createMaterial("gold", 0.87, 0.65, 0.18);

goldMaterial.emissiveColor =
    new BABYLON.Color3(0.50, 0.32, 0.05);

const pineMaterial =
    createMaterial("pine", 0.065, 0.16, 0.09);

const resourceMaterial =
    createMaterial("herbs", 0.24, 0.53, 0.18);


// ============================================================
// LIGHTING
// ============================================================

const ambientLight =
    new BABYLON.HemisphericLight(
        "ambient",
        new V3(0, 1, 0),
        scene
    );

ambientLight.intensity = 0.75;

ambientLight.groundColor =
    new BABYLON.Color3(0.20, 0.18, 0.16);

const sun =
    new BABYLON.DirectionalLight(
        "sun",
        new V3(-0.5, -1, 0.3),
        scene
    );

sun.position = new V3(100, 160, 20);

sun.intensity = 1.25;

sun.diffuse =
    new BABYLON.Color3(1, 0.91, 0.78);


// ============================================================
// SHADOWS
// ============================================================

const shadows =
    new BABYLON.ShadowGenerator(2048, sun);

shadows.usePercentageCloserFiltering = true;

shadows.filteringQuality =
    BABYLON.ShadowGenerator.QUALITY_MEDIUM;

shadows.bias = 0.0005;

shadows.normalBias = 0.03;


// ============================================================
// ATMOSPHERIC FOG
// ============================================================

scene.fogMode = BABYLON.Scene.FOGMODE_EXP2;

scene.fogDensity = 0.0035;

scene.fogColor =
    new BABYLON.Color3(0.51, 0.61, 0.69);


// ============================================================
// CINEMATIC TONE MAPPING
// ============================================================

const imageProcessing =
    scene.imageProcessingConfiguration;

imageProcessing.toneMappingEnabled = true;

imageProcessing.toneMappingType =
    BABYLON.ImageProcessingConfiguration.TONEMAPPING_ACES;

imageProcessing.exposure = 1.15;

imageProcessing.contrast = 1.10;


// ============================================================
// TERRAIN
// ============================================================

const CASTLE_X = 0;
const CASTLE_Z = 145;

function getTerrainHeight(x, z) {

    const hills =
        Math.sin(x * 0.023) * 4 +
        Math.cos(z * 0.028) * 2 +
        Math.sin((x + z) * 0.045) * 2;

    const detail =
        Math.sin(x * 0.13) *
        Math.cos(z * 0.11) * 0.5;

    const mountainMask =
        smoothstep(70, 250, Math.abs(x));

    const mountains =
        mountainMask * (
            60 +
            Math.sin(x * 0.04) * 22 +
            Math.cos(z * 0.05) * 17
        );

    const castleDistance =
        Math.hypot(
            x - CASTLE_X,
            z - CASTLE_Z
        );

    const plateau =
        1 - smoothstep(60, 120, castleDistance);

    const base = hills + detail + mountains;

    return base * (1 - plateau) + 30 * plateau;
}

function createTerrain() {

    const ground =
        BABYLON.MeshBuilder.CreateGround(
            "highlands",
            {
                width: 1000,
                height: 1000,
                subdivisions: 250,
                updatable: true
            },
            scene
        );

    const positions = ground.getVerticesData(
        BABYLON.VertexBuffer.PositionKind
    );

    const indices = ground.getIndices();

    const colors = [];
    const normals = [];

    for (let i = 0; i < positions.length; i += 3) {

        const x = positions[i];
        const z = positions[i + 2];

        const y = getTerrainHeight(x, z);

        positions[i + 1] = y;

        const variation = 0.85 + random() * 0.15;

        if (Math.abs(x) < 5 && z < 110) {

            colors.push(
                0.37 * variation,
                0.31 * variation,
                0.22 * variation,
                1
            );

        } else if (y > 62) {

            colors.push(
                0.63 * variation,
                0.65 * variation,
                0.67 * variation,
                1
            );

        } else if (y > 23) {

            colors.push(
                0.35 * variation,
                0.36 * variation,
                0.32 * variation,
                1
            );

        } else {

            colors.push(
                0.22 * variation,
                0.31 * variation,
                0.15 * variation,
                1
            );
        }
    }

    BABYLON.VertexData.ComputeNormals(
        positions,
        indices,
        normals
    );

    ground.updateVerticesData(
        BABYLON.VertexBuffer.PositionKind,
        positions,
        true
    );

    ground.updateVerticesData(
        BABYLON.VertexBuffer.NormalKind,
        normals
    );

    ground.setVerticesData(
        BABYLON.VertexBuffer.ColorKind,
        colors
    );

    ground.material =
        createMaterial("terrain", 1, 1, 1);

    ground.receiveShadows = true;
}

createTerrain();


// ============================================================
// GEOMETRY HELPERS
// ============================================================

function createBox(
    name,
    width,
    height,
    depth,
    material,
    parent = null
) {

    const mesh = BABYLON.MeshBuilder.CreateBox(
        name,
        {
            width: width,
            height: height,
            depth: depth
        },
        scene
    );

    mesh.material = material;

    mesh.receiveShadows = true;

    if (parent) {
        mesh.parent = parent;
    }

    shadows.addShadowCaster(mesh);

    return mesh;
}

function createSphere(
    name,
    diameter,
    material,
    parent = null
) {

    const mesh = BABYLON.MeshBuilder.CreateSphere(
        name,
        {
            diameter: diameter,
            segments: 12
        },
        scene
    );

    mesh.material = material;

    if (parent) {
        mesh.parent = parent;
    }

    shadows.addShadowCaster(mesh);

    return mesh;
}


// ============================================================
// MEDIEVAL FORTRESS
// ============================================================

function createCastle() {

    const baseY = 30;

    const radius = 44;

    const towerCount = 10;

    const towerPositions = [];

    for (let i = 0; i < towerCount; i++) {

        const angle =
            i * Math.PI * 2 / towerCount;

        const x =
            CASTLE_X + Math.cos(angle) * radius;

        const z =
            CASTLE_Z + Math.sin(angle) * radius;

        towerPositions.push(
            new V3(x, baseY, z)
        );

        const tower =
            BABYLON.MeshBuilder.CreateCylinder(
                "watchtower",
                {
                    height: 30,
                    diameter: 12,
                    tessellation: 16
                },
                scene
            );

        tower.position.set(x, baseY + 15, z);

        tower.material = stoneMaterial;

        tower.receiveShadows = true;

        shadows.addShadowCaster(tower);

        const roof =
            BABYLON.MeshBuilder.CreateCylinder(
                "towerRoof",
                {
                    height: 13,
                    diameterTop: 0,
                    diameterBottom: 14,
                    tessellation: 16
                },
                scene
            );

        roof.position.set(
            x,
            baseY + 36.5,
            z
        );

        roof.material = roofMaterial;

        shadows.addShadowCaster(roof);

        const flagPole = createBox(
            "flagPole",
            0.18,
            7,
            0.18,
            woodMaterial
        );

        flagPole.position.set(
            x,
            baseY + 45,
            z
        );

        const banner = createBox(
            "banner",
            3,
            2,
            0.12,
            redMaterial
        );

        banner.position.set(
            x + 1.5,
            baseY + 47,
            z
        );
    }

    for (let i = 0; i < towerCount; i++) {

        const a = towerPositions[i];

        const b = towerPositions[
            (i + 1) % towerCount
        ];

        const center = V3.Lerp(a, b, 0.5);

        const delta = b.subtract(a);

        const length = delta.length();

        const rotation =
            -Math.atan2(delta.z, delta.x);

        // Leave a gate in the southern wall.

        if (center.z < 105) {

            const gateTop = createBox(
                "gateTop",
                length,
                6,
                5,
                stoneMaterial
            );

            gateTop.position.set(
                center.x,
                baseY + 14,
                center.z
            );

            gateTop.rotation.y = rotation;

        } else {

            const wall = createBox(
                "fortressWall",
                length,
                17,
                5,
                stoneMaterial
            );

            wall.position.set(
                center.x,
                baseY + 8.5,
                center.z
            );

            wall.rotation.y = rotation;
        }

        const count = Math.floor(length / 3);

        for (let j = 0; j < count; j++) {

            const t = (j + 0.5) / count;

            const p = V3.Lerp(a, b, t);

            const block = createBox(
                "battlement",
                1.8,
                2,
                4,
                stoneMaterial
            );

            block.position.set(
                p.x,
                baseY + 18,
                p.z
            );

            block.rotation.y = rotation;
        }
    }

    const keep = createBox(
        "royalKeep",
        30,
        48,
        27,
        stoneMaterial
    );

    keep.position.set(
        CASTLE_X,
        baseY + 24,
        CASTLE_Z
    );

    const upperKeep = createBox(
        "upperKeep",
        19,
        23,
        17,
        stoneMaterial
    );

    upperKeep.position.set(
        CASTLE_X,
        baseY + 59.5,
        CASTLE_Z
    );

    const spire =
        BABYLON.MeshBuilder.CreateCylinder(
            "centralSpire",
            {
                height: 24,
                diameterTop: 0,
                diameterBottom: 29,
                tessellation: 4
            },
            scene
        );

    spire.rotation.y = Math.PI / 4;

    spire.position.set(
        CASTLE_X,
        baseY + 83,
        CASTLE_Z
    );

    spire.material = roofMaterial;

    shadows.addShadowCaster(spire);
}

createCastle();


// ============================================================
// PROCEDURAL FOREST
// ============================================================

function createForest() {

    const tree =
        BABYLON.MeshBuilder.CreateCylinder(
            "pineTree",
            {
                height: 10,
                diameterTop: 0,
                diameterBottom: 4,
                tessellation: 7
            },
            scene
        );

    tree.material = pineMaterial;

    const matrices = [];

    for (let i = 0; i < 3500; i++) {

        const x = (random() - 0.5) * 920;

        const z = (random() - 0.5) * 920;

        const y = getTerrainHeight(x, z);

        if (Math.abs(x) < 12) {
            continue;
        }

        if (
            Math.hypot(
                x - CASTLE_X,
                z - CASTLE_Z
            ) < 75
        ) {
            continue;
        }

        if (y > 55) {
            continue;
        }

        const size = 0.5 + random() * 1.3;

        const matrix = BABYLON.Matrix.Compose(
            new V3(size, size, size),

            BABYLON.Quaternion.FromEulerAngles(
                0,
                random() * Math.PI * 2,
                0
            ),

            new V3(
                x,
                y + 5 * size,
                z
            )
        );

        matrices.push(...matrix.asArray());
    }

    tree.thinInstanceSetBuffer(
        "matrix",
        new Float32Array(matrices),
        16,
        true
    );

    tree.thinInstanceRefreshBoundingInfo();

    tree.receiveShadows = true;
}

createForest();


// ============================================================
// PLAYER AND HORSE
// ============================================================

const player =
    new BABYLON.TransformNode("player", scene);

player.position.set(
    0,
    getTerrainHeight(0, -65),
    -65
);

const horseVisual =
    new BABYLON.TransformNode("horseVisual", scene);

horseVisual.parent = player;

const horseBody = createSphere(
    "horseBody",
    1,
    horseMaterial,
    horseVisual
);

horseBody.scaling.set(1.05, 1.15, 2.35);

horseBody.position.set(0, 1.30, 0);

const horseNeck = createBox(
    "horseNeck",
    0.50,
    1.10,
    0.55,
    horseMaterial,
    horseVisual
);

horseNeck.position.set(0, 1.92, 0.92);

horseNeck.rotation.x = 0.35;

const horseHead = createBox(
    "horseHead",
    0.46,
    0.48,
    0.92,
    horseMaterial,
    horseVisual
);

horseHead.position.set(0, 2.35, 1.30);

const mane = createBox(
    "horseMane",
    0.17,
    0.85,
    0.22,
    leatherMaterial,
    horseVisual
);

mane.position.set(0, 2.04, 0.66);

const tail = createBox(
    "horseTail",
    0.13,
    1.05,
    0.18,
    leatherMaterial,
    horseVisual
);

tail.position.set(0, 1.03, -1.12);

tail.rotation.x = 0.25;

const horseLegs = [];

for (const x of [-0.32, 0.32]) {

    for (const z of [-0.70, 0.70]) {

        const leg = createBox(
            "horseLeg",
            0.19,
            1.20,
            0.22,
            horseMaterial,
            horseVisual
        );

        leg.position.set(x, 0.63, z);

        horseLegs.push(leg);
    }
}

const saddle = createBox(
    "saddle",
    0.87,
    0.20,
    0.85,
    leatherMaterial,
    horseVisual
);

saddle.position.set(0, 1.85, -0.08);


// ============================================================
// KNIGHT
// ============================================================

const knightBody = createBox(
    "knightArmor",
    0.72,
    0.95,
    0.43,
    armorMaterial,
    horseVisual
);

knightBody.position.set(0, 2.35, -0.08);

const helmet = createSphere(
    "knightHelmet",
    0.56,
    armorMaterial,
    horseVisual
);

helmet.position.set(0, 3.03, -0.02);

const visor = createBox(
    "helmetVisor",
    0.42,
    0.075,
    0.09,
    leatherMaterial,
    horseVisual
);

visor.position.set(0, 3.05, 0.23);

const cape = createBox(
    "knightCape",
    0.83,
    1.20,
    0.08,
    redMaterial,
    horseVisual
);

cape.position.set(0, 2.20, -0.36);

cape.rotation.x = 0.18;

for (const side of [-1, 1]) {

    const shoulder = createSphere(
        "shoulderArmor",
        0.37,
        armorMaterial,
        horseVisual
    );

    shoulder.position.set(
        side * 0.43,
        2.65,
        -0.04
    );

    const boot = createBox(
        "riderBoot",
        0.23,
        0.85,
        0.35,
        leatherMaterial,
        horseVisual
    );

    boot.position.set(
        side * 0.53,
        1.45,
        0.05
    );
}

const sword = createBox(
    "sword",
    0.075,
    1.6,
    0.10,
    armorMaterial,
    horseVisual
);

sword.position.set(0.60, 2.35, 0.18);

sword.rotation.z = -0.35;


// ============================================================
// THIRD-PERSON CAMERA
// ============================================================

const camera =
    new BABYLON.FreeCamera(
        "thirdPersonCamera",
        new V3(0, 5, -73),
        scene
    );

camera.minZ = 0.1;

camera.maxZ = 1500;

camera.fov = 0.95;

camera.inputs.clear();

scene.activeCamera = camera;


// ============================================================
// NPC CREATION
// ============================================================

function createNPC(name, x, z, material) {

    const npc =
        new BABYLON.TransformNode(name, scene);

    npc.position.set(
        x,
        getTerrainHeight(x, z),
        z
    );

    const body = createBox(
        name + "Body",
        0.75,
        1.35,
        0.45,
        material,
        npc
    );

    body.position.y = 0.80;

    const head = createSphere(
        name + "Head",
        0.58,
        armorMaterial,
        npc
    );

    head.position.y = 1.72;

    return npc;
}

const blacksmith =
    createNPC("Edric", 2, -35, woodMaterial);

const questMarker =
    BABYLON.MeshBuilder.CreatePolyhedron(
        "questMarker",
        {
            type: 1,
            size: 0.45
        },
        scene
    );

questMarker.material = goldMaterial;

questMarker.parent = blacksmith;

questMarker.position.y = 3.7;


// ============================================================
// ENEMIES
// ============================================================

const enemies = [];

for (let i = 0; i < 5; i++) {

    const x = (random() - 0.5) * 22;

    const z = 5 + random() * 35;

    const npc = createNPC(
        "soldier_" + i,
        x,
        z,
        redMaterial
    );

    enemies.push({
        node: npc,
        health: 60,
        cooldown: 0
    });
}


// ============================================================
// RESOURCE GATHERING
// ============================================================

const resources = [];

for (let i = 0; i < 80; i++) {

    const x = (random() - 0.5) * 75;

    const z = (random() - 0.5) * 150;

    const herb = createSphere(
        "healingHerb",
        0.70,
        resourceMaterial
    );

    herb.position.set(
        x,
        getTerrainHeight(x, z) + 0.30,
        z
    );

    resources.push(herb);
}


// ============================================================
// GAME STATE
// ============================================================

const state = {

    health: 100,

    stamina: 100,

    gold: 25,

    herbs: 0,

    reputation: 0,

    crownReputation: 0,

    quest: "available",

    speed: 0,

    heading: 0,

    verticalVelocity: 0,

    jumpHeight: 0,

    attackCooldown: 0,

    timeOfDay: 11,

    dialogueOpen: false
};

const keys = {};

let elapsedTime = 0;

let messageTimer = 0;

let gaitPhase = 0;


// ============================================================
// UI HELPERS
// ============================================================

function showMessage(text, duration = 3) {

    document.getElementById("message").textContent =
        text;

    messageTimer = duration;
}

function showPrompt(text) {

    const prompt = document.getElementById("prompt");

    prompt.textContent = text;

    prompt.style.display = text ? "block" : "none";
}

function updateQuestUI() {

    let text = "";

    if (state.quest === "available") {

        text =
            "THE PRICE OF LOYALTY<br><br>" +
            "Speak with Edric near the road ahead.";

    } else if (state.quest === "villagers") {

        text =
            "THE PRICE OF LOYALTY<br><br>" +
            "Defeat the five red-clad soldiers " +
            "along the road north.";

    } else if (state.quest === "crown") {

        text =
            "LOYAL TO THE CROWN<br><br>" +
            "Travel north to the fortress gate.";

    } else {

        text =
            "QUEST COMPLETE<br><br>" +
            "Your decision has changed your reputation.";
    }

    document.getElementById("questText").innerHTML =
        text;

    questMarker.setEnabled(
        state.quest === "available"
    );
}


// ============================================================
// DIALOGUE AND QUEST BRANCHES
// ============================================================

function openDialogue() {

    state.dialogueOpen = true;

    state.speed = 0;

    document.getElementById("dialogue").style.display =
        "block";
}

function closeDialogue() {

    state.dialogueOpen = false;

    document.getElementById("dialogue").style.display =
        "none";
}

function chooseQuest(choice) {

    if (choice === 1) {

        state.quest = "villagers";

        state.reputation += 10;

        state.crownReputation -= 5;

        showMessage("You have sided with the villagers.");

    } else {

        state.quest = "crown";

        state.crownReputation += 15;

        state.reputation -= 10;

        showMessage("You have pledged loyalty to the crown.");
    }

    closeDialogue();

    updateQuestUI();
}

function checkQuestProgress() {

    if (state.quest === "villagers") {

        const allDefeated =
            enemies.every(enemy => enemy.health <= 0);

        if (allDefeated) {

            state.quest = "complete";

            state.gold += 100;

            state.reputation += 30;

            showMessage(
                "Quest complete! +100 Gold, +30 Village Reputation",
                5
            );

            updateQuestUI();
        }
    }

    if (state.quest === "crown") {

        const gateDistance = Math.hypot(
            player.position.x,
            player.position.z - 100
        );

        if (gateDistance < 13) {

            state.quest = "complete";

            state.gold += 150;

            state.crownReputation += 25;

            showMessage(
                "Quest complete! +150 Gold, +25 Crown Reputation",
                5
            );

            updateQuestUI();
        }
    }
}


// ============================================================
// INTERACTIONS
// ============================================================

function findNearbyResource() {

    return resources.find(resource =>

        resource.isEnabled() &&

        distance2D(
            resource.position,
            player.position
        ) < 3
    );
}

function interact() {

    if (state.dialogueOpen) {
        return;
    }

    if (
        distance2D(
            player.position,
            blacksmith.position
        ) < 5 &&

        state.quest === "available"
    ) {

        openDialogue();

        return;
    }

    const resource = findNearbyResource();

    if (resource) {

        resource.setEnabled(false);

        state.herbs++;

        state.health = Math.min(
            100,
            state.health + 10
        );

        showMessage("Healing herb gathered. +10 Health");
    }
}

function updateInteractionPrompt() {

    if (state.dialogueOpen) {

        showPrompt("");

        return;
    }

    if (
        distance2D(
            player.position,
            blacksmith.position
        ) < 5 &&

        state.quest === "available"
    ) {

        showPrompt("[E] Speak with Edric");

        return;
    }

    if (findNearbyResource()) {

        showPrompt("[E] Gather Healing Herb");

        return;
    }

    showPrompt("");
}


// ============================================================
// COMBAT
// ============================================================

function attack() {

    if (
        state.dialogueOpen ||
        state.attackCooldown > 0
    ) {
        return;
    }

    state.attackCooldown = 0.55;

    let closest = null;

    let closestDistance = 4.5;

    for (const enemy of enemies) {

        if (enemy.health <= 0) {
            continue;
        }

        const distance = distance2D(
            player.position,
            enemy.node.position
        );

        if (distance < closestDistance) {

            closestDistance = distance;

            closest = enemy;
        }
    }

    if (closest) {

        closest.health -= 30;

        showMessage("Sword strike: 30 damage", 0.7);

        if (closest.health <= 0) {

            closest.node.setEnabled(false);

            state.gold += 15;

            showMessage("Soldier defeated. +15 Gold");
        }
    }
}

function updateEnemies(dt) {

    for (const enemy of enemies) {

        if (enemy.health <= 0) {
            continue;
        }

        if (state.crownReputation >= 10) {
            continue;
        }

        const distance = distance2D(
            enemy.node.position,
            player.position
        );

        enemy.cooldown -= dt;

        if (distance < 15 && distance > 2.2) {

            const dx =
                player.position.x - enemy.node.position.x;

            const dz =
                player.position.z - enemy.node.position.z;

            enemy.node.position.x +=
                dx / distance * 2.1 * dt;

            enemy.node.position.z +=
                dz / distance * 2.1 * dt;

            enemy.node.position.y =
                getTerrainHeight(
                    enemy.node.position.x,
                    enemy.node.position.z
                );

            enemy.node.rotation.y =
                Math.atan2(dx, dz);
        }

        if (distance <= 2.3 && enemy.cooldown <= 0) {

            state.health -= 8;

            enemy.cooldown = 1.4;

            if (state.health <= 0) {

                state.health = 100;

                state.gold = Math.max(
                    0,
                    state.gold - 10
                );

                resetPosition();

                showMessage(
                    "You were defeated. -10 Gold",
                    4
                );
            }
        }
    }
}


// ============================================================
// SAVE AND LOAD
// ============================================================

function saveGame() {

    const saveData = {

        version: 1,

        player: {
            x: player.position.x,
            z: player.position.z
        },

        state: {
            health: state.health,
            stamina: state.stamina,
            gold: state.gold,
            herbs: state.herbs,
            reputation: state.reputation,
            crownReputation: state.crownReputation,
            quest: state.quest,
            heading: state.heading,
            timeOfDay: state.timeOfDay
        },

        enemies: enemies.map(enemy => ({
            health: enemy.health,
            x: enemy.node.position.x,
            z: enemy.node.position.z
        })),

        resources: resources.map(
            resource => resource.isEnabled()
        )
    };

    try {

        localStorage.setItem(
            "crownfall_save_v1",
            JSON.stringify(saveData)
        );

        showMessage("Game saved.");

    } catch (error) {

        showMessage("Could not save game.");
    }
}

function loadGame() {

    try {

        const raw = localStorage.getItem(
            "crownfall_save_v1"
        );

        if (!raw) {

            showMessage("No saved game found.");

            return;
        }

        const data = JSON.parse(raw);

        if (data.version !== 1) {

            showMessage("Incompatible save.");

            return;
        }

        Object.assign(state, data.state);

        state.speed = 0;

        state.jumpHeight = 0;

        state.verticalVelocity = 0;

        state.attackCooldown = 0;

        closeDialogue();

        player.position.set(
            data.player.x,
            getTerrainHeight(
                data.player.x,
                data.player.z
            ),
            data.player.z
        );

        data.enemies.forEach((savedEnemy, index) => {

            const enemy = enemies[index];

            if (!enemy) {
                return;
            }

            enemy.health = savedEnemy.health;

            enemy.node.setEnabled(
                enemy.health > 0
            );

            enemy.node.position.set(
                savedEnemy.x,
                getTerrainHeight(
                    savedEnemy.x,
                    savedEnemy.z
                ),
                savedEnemy.z
            );
        });

        data.resources.forEach((enabled, index) => {

            if (resources[index]) {

                resources[index].setEnabled(enabled);
            }
        });

        updateQuestUI();

        showMessage("Saved game loaded.");

    } catch (error) {

        showMessage("Could not load save.");
    }
}


// ============================================================
// KEYBOARD INPUT
// ============================================================

function resetPosition() {

    player.position.set(
        0,
        getTerrainHeight(0, -65),
        -65
    );

    state.heading = 0;

    state.speed = 0;

    state.jumpHeight = 0;

    state.verticalVelocity = 0;
}

window.addEventListener("keydown", event => {

    keys[event.code] = true;

    if (event.code === "Space") {

        event.preventDefault();
    }

    if (event.repeat) {
        return;
    }

    if (event.code === "Escape") {

        closeDialogue();

        return;
    }

    if (state.dialogueOpen) {
        return;
    }

    switch (event.code) {

        case "KeyE":
            interact();
            break;

        case "KeyF":
            attack();
            break;

        case "KeyP":
            saveGame();
            break;

        case "KeyL":
            loadGame();
            break;

        case "KeyR":
            resetPosition();
            break;

        case "Space":

            if (
                state.jumpHeight === 0 &&
                state.stamina >= 10
            ) {

                state.verticalVelocity = 6.3;

                state.stamina -= 10;
            }

            break;
    }
});

window.addEventListener("keyup", event => {

    keys[event.code] = false;
});

window.addEventListener("blur", () => {

    for (const key of Object.keys(keys)) {

        keys[key] = false;
    }
});


// ============================================================
// HORSE MOVEMENT
// ============================================================

function updateHorse(dt) {

    const forward = keys["KeyW"] ? 1 : 0;

    const reverse = keys["KeyS"] ? 1 : 0;

    const steering =
        (keys["KeyD"] ? 1 : 0) -
        (keys["KeyA"] ? 1 : 0);

    const sprinting =
        (
            keys["ShiftLeft"] ||
            keys["ShiftRight"]
        ) &&
        state.stamina > 5 &&
        forward;

    let targetSpeed = 0;

    if (forward) {

        targetSpeed = sprinting ? 15 : 7;
    }

    if (reverse) {

        targetSpeed = -3;
    }

    const directionX = Math.sin(state.heading);

    const directionZ = Math.cos(state.heading);

    const currentHeight = getTerrainHeight(
        player.position.x,
        player.position.z
    );

    const aheadHeight = getTerrainHeight(
        player.position.x + directionX,
        player.position.z + directionZ
    );

    const slope = aheadHeight - currentHeight;

    if (targetSpeed > 0) {

        targetSpeed *= clamp(
            1 - Math.max(0, slope) * 0.55,
            0.40,
            1
        );
    }

    const acceleration =
        targetSpeed > state.speed ? 5 : 9;

    state.speed += clamp(
        targetSpeed - state.speed,
        -acceleration * dt,
        acceleration * dt
    );

    const speedRatio =
        Math.abs(state.speed) / 15;

    const turnRate =
        1.8 * (1 - speedRatio * 0.65);

    state.heading += steering * turnRate * dt;

    player.rotation.y = state.heading;

    player.position.x +=
        Math.sin(state.heading) * state.speed * dt;

    player.position.z +=
        Math.cos(state.heading) * state.speed * dt;

    player.position.x = clamp(
        player.position.x,
        -485,
        485
    );

    player.position.z = clamp(
        player.position.z,
        -485,
        485
    );

    if (sprinting && state.speed > 7) {

        state.stamina -= 7 * dt;

    } else if (Math.abs(state.speed) < 7.5) {

        state.stamina += 5 * dt;
    }

    state.stamina = clamp(state.stamina, 0, 100);

    state.verticalVelocity -= 15 * dt;

    state.jumpHeight +=
        state.verticalVelocity * dt;

    if (state.jumpHeight <= 0) {

        state.jumpHeight = 0;

        state.verticalVelocity = 0;
    }

    player.position.y =
        getTerrainHeight(
            player.position.x,
            player.position.z
        ) + state.jumpHeight;

    // Procedural horse animation.

    gaitPhase +=
        dt * (3 + Math.abs(state.speed));

    const movement =
        Math.min(1, Math.abs(state.speed) / 3);

    horseVisual.position.y =
        Math.sin(gaitPhase * 2) *
        0.055 *
        movement;

    horseVisual.rotation.x =
        -Math.atan(slope) * 0.4;

    horseVisual.rotation.z =
        -steering * speedRatio * 0.12;

    horseLegs.forEach((leg, index) => {

        const phase =
            index === 0 || index === 3
                ? 0
                : Math.PI;

        leg.rotation.x =
            Math.sin(gaitPhase + phase) *
            0.50 *
            movement;
    });

    tail.rotation.z =
        Math.sin(elapsedTime * 3) * 0.15;

    cape.rotation.x =
        0.18 +
        movement * 0.25 +
        Math.sin(elapsedTime * 6) * 0.035;

    state.attackCooldown = Math.max(
        0,
        state.attackCooldown - dt
    );

    sword.rotation.z =
        -0.35 +
        Math.sin(
            state.attackCooldown / 0.55 * Math.PI
        ) * 1.8;
}


// ============================================================
// CAMERA
// ============================================================

function updateCamera(dt) {

    const cameraDistance =
        7.5 + Math.abs(state.speed) * 0.13;

    const desiredX =
        player.position.x -
        Math.sin(state.heading) * cameraDistance;

    const desiredZ =
        player.position.z -
        Math.cos(state.heading) * cameraDistance;

    const desiredY = Math.max(
        player.position.y + 4.5,
        getTerrainHeight(desiredX, desiredZ) + 1.5
    );

    const desiredPosition = new V3(
        desiredX,
        desiredY,
        desiredZ
    );

    const smoothing = 1 - Math.exp(-6 * dt);

    camera.position.copyFrom(
        V3.Lerp(
            camera.position,
            desiredPosition,
            smoothing
        )
    );

    camera.setTarget(
        new V3(
            player.position.x +
                Math.sin(state.heading) * 3,

            player.position.y + 2.1,

            player.position.z +
                Math.cos(state.heading) * 3
        )
    );

    const targetFov =
        0.95 + Math.abs(state.speed) * 0.006;

    camera.fov +=
        (targetFov - camera.fov) * smoothing;
}


// ============================================================
// DAY AND NIGHT CYCLE
// ============================================================

function updateLighting(dt) {

    state.timeOfDay =
        (state.timeOfDay + dt * 0.035) % 24;

    const angle =
        (state.timeOfDay - 6) / 24 *
        Math.PI * 2;

    const daylight = Math.max(
        0,
        Math.sin(angle)
    );

    sun.direction = new V3(
        -Math.cos(angle),
        -Math.max(0.15, daylight),
        0.35
    ).normalize();

    sun.intensity = daylight * 1.35;

    ambientLight.intensity =
        0.24 + daylight * 0.55;

    const sky = new BABYLON.Color3(
        0.035 + daylight * 0.48,
        0.055 + daylight * 0.56,
        0.10 + daylight * 0.59
    );

    scene.fogColor = sky;

    scene.clearColor =
        new BABYLON.Color4(
            sky.r,
            sky.g,
            sky.b,
            1
        );

    questMarker.rotation.y += dt * 1.5;

    questMarker.position.y =
        3.7 +
        Math.sin(elapsedTime * 2.5) * 0.20;
}


// ============================================================
// HUD
// ============================================================

function updateHUD() {

    document.getElementById("health").style.width =
        clamp(state.health, 0, 100) + "%";

    document.getElementById("stamina").style.width =
        state.stamina + "%";

    document.getElementById("inventory").innerHTML =
        "Gold: " + state.gold +
        " &nbsp; | &nbsp; Herbs: " + state.herbs +
        "<br><br>Village Reputation: " +
        state.reputation +
        "<br>Crown Reputation: " +
        state.crownReputation;

    const hours = Math.floor(state.timeOfDay);

    const minutes = Math.floor(
        (state.timeOfDay - hours) * 60
    );

    const timeString =
        String(hours).padStart(2, "0") +
        ":" +
        String(minutes).padStart(2, "0");

    document.getElementById("stats").innerHTML =
        "FPS: " + engine.getFps().toFixed(0) +
        "<br>Speed: " +
        (Math.abs(state.speed) * 3.6).toFixed(1) +
        " km/h" +
        "<br>Time: " + timeString +
        "<br>X: " + player.position.x.toFixed(1) +
        "<br>Z: " + player.position.z.toFixed(1) +
        "<br>Active meshes: " +
        scene.getActiveMeshes().length;
}


// ============================================================
// MAIN GAME LOOP
// ============================================================

let accumulator = 0;

let hudTimer = 0;

const fixedStep = 1 / 60;

function updateSimulation(dt) {

    if (state.dialogueOpen) {
        return;
    }

    elapsedTime += dt;

    updateHorse(dt);

    updateEnemies(dt);

    updateLighting(dt);

    checkQuestProgress();

    if (messageTimer > 0) {

        messageTimer -= dt;

        if (messageTimer <= 0) {

            document.getElementById(
                "message"
            ).textContent = "";
        }
    }
}

updateQuestUI();

scene.executeWhenReady(() => {

    document.getElementById(
        "loading"
    ).style.display = "none";

    showMessage(
        "Welcome to Glacierwatch Valley",
        4
    );
});

engine.runRenderLoop(() => {

    const dt = Math.min(
        engine.getDeltaTime() / 1000,
        0.1
    );

    accumulator += dt;

    while (accumulator >= fixedStep) {

        updateSimulation(fixedStep);

        accumulator -= fixedStep;
    }

    updateCamera(dt);

    hudTimer += dt;

    if (hudTimer >= 0.10) {

        updateHUD();

        updateInteractionPrompt();

        hudTimer = 0;
    }

    scene.render();
});

window.addEventListener("resize", () => {

    engine.resize();
});

</script>

</body>

</html>
"""


# ============================================================
# PYTHON LOCAL GAME SERVER
# ============================================================

def create_game_files():
    """Write the embedded game client to the game directory."""

    HTML_FILE.write_text(
        GAME_HTML,
        encoding="utf-8"
    )

    print(f"Game files created: {HTML_FILE}")


def start_game():
    """Start the local HTTP server and open the game."""

    create_game_files()

    host = "127.0.0.1"
    port = 8000

    handler = partial(
        SimpleHTTPRequestHandler,
        directory=str(GAME_DIRECTORY)
    )

    try:
        server = ThreadingHTTPServer(
            (host, port),
            handler
        )

    except OSError as error:

        print()
        print("Unable to start the local game server.")
        print(f"Port {port} may already be in use.")
        print(f"Details: {error}")
        print()
        print("Stop the previous game process or change the port.")

        return

    url = f"http://{host}:{port}/"

    print()
    print("=" * 60)
    print("       CROWNFALL - THE SHATTERED DOMINION")
    print("=" * 60)
    print()
    print("Game server started successfully.")
    print()
    print(f"Game URL: {url}")
    print()
    print("CONTROLS")
    print("-" * 60)
    print("W / S       Move forward and reverse")
    print("A / D       Turn horse")
    print("SHIFT       Gallop")
    print("SPACE       Jump")
    print("E           Interact and gather")
    print("F           Sword attack")
    print("P           Save game")
    print("L           Load game")
    print("R           Reset player position")
    print("ESC         Close dialogue")
    print()
    print("Stop the server using Ctrl+C or PyCharm's Stop button.")
    print("=" * 60)

    browser_timer = threading.Timer(
        1.0,
        webbrowser.open,
        args=(url,)
    )

    browser_timer.daemon = True

    browser_timer.start()

    try:

        server.serve_forever()

    except KeyboardInterrupt:

        print("\nShutting down Crownfall...")

    finally:

        server.server_close()

        print("Game server stopped.")


# ============================================================
# APPLICATION ENTRY POINT
# ============================================================

if __name__ == "__main__":

    start_game()