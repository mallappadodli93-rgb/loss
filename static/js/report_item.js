let reportMapInstance = null;
let reportMarker = null;

function updateMapPosition(lat, lng) {
    if (!reportMapInstance || typeof google === "undefined") return;
    const pos = { lat: parseFloat(lat), lng: parseFloat(lng) };
    if (Number.isNaN(pos.lat) || Number.isNaN(pos.lng)) return;

    reportMapInstance.setCenter(pos);
    reportMapInstance.setZoom(17);

    if (!reportMarker) {
        reportMarker = new google.maps.Marker({
            position: pos,
            map: reportMapInstance,
            draggable: true,
        });
        reportMarker.addListener("dragend", (event) => {
            setLatLngInputs(event.latLng.lat(), event.latLng.lng());
        });
    } else {
        reportMarker.setPosition(pos);
    }
}

function setLatLngInputs(lat, lng) {
    const latInput = document.getElementById("latitude");
    const lngInput = document.getElementById("longitude");
    if (latInput) latInput.value = Number(lat).toFixed(6);
    if (lngInput) lngInput.value = Number(lng).toFixed(6);
}

window.initReportMap = function () {
    const mapEl = document.getElementById("reportMap");
    if (!mapEl || typeof google === "undefined") return;

    const latVal = parseFloat(document.getElementById("latitude")?.value) || 12.9716;
    const lngVal = parseFloat(document.getElementById("longitude")?.value) || 77.5946;

    reportMapInstance = new google.maps.Map(mapEl, {
        center: { lat: latVal, lng: lngVal },
        zoom: 16,
    });

    reportMapInstance.addListener("click", (event) => {
        const lat = event.latLng.lat();
        const lng = event.latLng.lng();
        setLatLngInputs(lat, lng);
        updateMapPosition(lat, lng);
    });
};

document.addEventListener("DOMContentLoaded", () => {
    // Image preview before upload
    const imageInput = document.getElementById("item_image");
    const previewContainer = document.getElementById("imagePreviewContainer");
    const previewImg = document.getElementById("imagePreview");

    if (imageInput && previewContainer && previewImg) {
        imageInput.addEventListener("change", () => {
            const file = imageInput.files?.[0];
            if (!file) {
                previewContainer.classList.add("d-none");
                return;
            }
            const reader = new FileReader();
            reader.onload = (e) => {
                previewImg.src = e.target.result;
                previewContainer.classList.remove("d-none");
            };
            reader.readAsDataURL(file);
        });
    }

    // Browser Geolocation API
    const geoBtn = document.getElementById("getCurrentLocationBtn");
    const statusEl = document.getElementById("locationStatus");

    if (geoBtn) {
        geoBtn.addEventListener("click", () => {
            if (!navigator.geolocation) {
                if (statusEl) statusEl.textContent = "Geolocation is not supported by your browser.";
                return;
            }
            if (statusEl) statusEl.textContent = "Detecting your current location...";
            navigator.geolocation.getCurrentPosition(
                (position) => {
                    const { latitude, longitude } = position.coords;
                    setLatLngInputs(latitude, longitude);
                    updateMapPosition(latitude, longitude);
                    if (statusEl) {
                        statusEl.textContent = `Location detected: ${latitude.toFixed(5)}, ${longitude.toFixed(5)}`;
                    }
                },
                (err) => {
                    if (statusEl) statusEl.textContent = `Unable to get location: ${err.message}`;
                },
                { enableHighAccuracy: true, timeout: 10000 }
            );
        });
    }

    // Bootstrap form validation
    document.querySelectorAll(".needs-validation").forEach((form) => {
        form.addEventListener("submit", (event) => {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add("was-validated");
        });
    });
});
