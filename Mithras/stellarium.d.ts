// TypeScript declaration stubs for Stellarium 26.3 scripting API (*.ssc).
// Used by VS Code / Antigravity JS/TS LSP (jsconfig.json) for autocomplete and checks.

declare namespace core {
    function clear(state?: "natural" | "starchart" | "deepspace" | "galactic" | "supergalactic"): void;
    function setTimeRate(ts: number): void;
    function getTimeRate(): number;
    function setJDay(jd: number): void;
    function getJDay(): number;
    function setDate(dateStr: string, spec?: string, dateIsDT?: boolean): void;
    function setDiskViewport(b: boolean): void;
    function setProjectionMode(id: string): void;
    function setSkyCulture(id: string): void;
    function getSkyCulture(): string;
    function setObserverLocation(
        longitude: number,
        latitude: number,
        altitude?: number,
        duration?: number,
        name?: string,
        planet?: string
    ): void;
    function moveToRaDec(ra: string | number, dec: string | number, duration?: number): void;
    function moveToRaDecJ2000(ra: string | number, dec: string | number, duration?: number): void;
    function moveToAltAzi(alt: string | number, azi: string | number, duration?: number): void;
    function selectObjectByName(name: string, pointer?: boolean): void;
    function wait(t: number): void;
    function pauseScript(): void;
    function screenshot(prefix: string, invert?: boolean, dir?: string, overwrite?: boolean, format?: string): void;
    function debug(msg: string): void;
    function output(msg: string): void;
}

declare namespace ConstellationMgr {
    function setFlagLines(displayed: boolean): void;
    function setFlagLabels(displayed: boolean): void;
    function setFlagArt(displayed: boolean): void;
    function setFlagBoundaries(displayed: boolean): void;
    function setArtIntensity(intensity: number): void;
    function setFlagIsolateSelected(isolate: boolean): void;
}

declare namespace GridLinesMgr {
    function setFlagEquatorLine(displayed: boolean): void;
    function setFlagEclipticLine(displayed: boolean): void;
    function setFlagEquinoxPoints(displayed: boolean): void;
    function setFlagSolsticePoints(displayed: boolean): void;
    function setFlagEquatorJ2000Line(displayed: boolean): void;
    function setFlagEclipticJ2000Line(displayed: boolean): void;
    function setFlagEquatorGrid(displayed: boolean): void;
    function setFlagAzimuthalGrid(displayed: boolean): void;
    function setFlagMeridianLine(displayed: boolean): void;
    function setFlagHorizonLine(displayed: boolean): void;
    function setFlagGridlines(displayed: boolean): void;
}

declare namespace LandscapeMgr {
    function setFlagLandscape(displayed: boolean): void;
    function setFlagAtmosphere(displayed: boolean): void;
    function setFlagFog(displayed: boolean): void;
    function setFlagCardinalPoints(displayed: boolean): void;
    function getFlagCardinalPoints(): boolean;
    function setCurrentLandscapeName(name: string, duration?: number): boolean;
    function setCurrentLandscapeID(id: string, duration?: number): boolean;
}

declare namespace StelMovementMgr {
    function setEquatorialMount(b: boolean): void;
    function setFlagTracking(b: boolean): void;
    function zoomTo(aimFov: number, zoomDuration?: number): void;
    function getCurrentFov(): number;
}

declare namespace LabelMgr {
    function labelScreen(
        text: string,
        x: number,
        y: number,
        visible?: boolean,
        fontSize?: number,
        fontColor?: string,
        autoDelete?: boolean,
        autoDeleteTimeoutMs?: number
    ): number;
    function labelObject(
        text: string,
        objectName: string,
        visible?: boolean,
        fontSize?: number,
        fontColor?: string,
        side?: string,
        labelDistance?: number,
        style?: string,
        autoDelete?: boolean,
        autoDeleteTimeoutMs?: number
    ): number;
    function deleteLabel(id: number): boolean;
    function deleteAllLabels(): number;
}

declare namespace SolarSystem {
    function setFlagLabels(b: boolean): void;
    function setFlagPlanets(b: boolean): void;
    function setFlagOrbits(b: boolean): void;
    function setFlagMoonScale(b: boolean): void;
}

declare namespace ScreenImageMgr {
    function createScreenImage(
        id: string,
        filename: string,
        x: number,
        y: number,
        scale?: number,
        visible?: boolean,
        alpha?: number,
        fadeDuration?: number
    ): void;
    function deleteImage(id: string): void;
    function deleteAllImages(): void;
}
