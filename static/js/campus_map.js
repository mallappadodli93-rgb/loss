let campusMap = null;
let activeInfoWindow = null;
let renderedMarkers = [];
let userLocationMarker = null;
let selectedTypeFilter = "all";
let selectedCategoryFilter = "all";

function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text || "";
    return div.innerHTML;
}

function renderCampusMarkers() {
    if (!campusMap || typeof google === "undefined") return;

    renderedMarkers.forEach((m) => m.setMap(null));
    renderedMarkers = [];

    const allMarkers = window.CAMPUS_MARKERS || [];
    const filtered = allMarkers.filter((item) => {
        const typeMatch = selectedTypeFilter === "all" || item.item_type === selectedTypeFilter;
        const catMatch = selectedCategoryFilter === "all" || item.category === selectedCategoryFilter;
        return typeMatch && catMatch;
    });

    const countEl = document.getElementById("mapMarkerCount");
    if (countEl) {
        countEl.textContent = `${filtered.length} shown`;
    }

    filtered.forEach((item) => {
        const isLost = item.item_type === "lost";
        const iconUrl = isLost
            ? "https://maps.google.com/mapfiles/ms/icons/red-dot.png"
            : "https://maps.google.com/mapfiles/ms/icons/green-dot.png";

        const marker = new google.maps.Marker({
            position: { lat: item.lat, lng: item.lng },
            map: campusMap,
            title: item.title,
            icon: iconUrl,
        });

        marker.addListener("click", () => {
            const badgeClass = isLost ? "bg-danger" : "bg-success";
            const imgHtml = item.image_url
                ? `<img src="${escapeHtml(item.image_url)}" alt="${escapeHtml(item.title)}" style="width:100%;max-height:130px;object-fit:cover;border-radius:6px;margin-bottom:8px;">`
                : "";
            const directionsUrl = `https://www.google.com/maps/dir/?api=1&destination=${item.lat},${item.lng}`;

            const content = `
                <div style="max-width: 250px; font-family: system-ui, sans-serif;">
                    ${imgHtml}
                    <div class="d-flex align-items-center gap-1 mb-1">
                        <span class="badge ${badgeClass}">${escapeHtml(item.item_type.toUpperCase())}</span>
                        <span class="badge bg-secondary">${escapeHtml(item.category)}</span>
                    </div>
                    <h6 class="fw-bold mb-1">${escapeHtml(item.title)}</h6>
                    <p class="small text-muted mb-1">${escapeHtml(item.description)}</p>
                    <p class="small mb-2"><strong>Last-seen/Reported:</strong> ${escapeHtml(item.location_name)}</p>
                    <a href="${directionsUrl}" target="_blank" rel="noopener noreferrer" class="btn btn-sm btn-primary w-100">
                        Get Directions
                    </a>
                </div>
            `;

            if (!activeInfoWindow) {
                activeInfoWindow = new google.maps.InfoWindow();
            }
            activeInfoWindow.setContent(content);
            activeInfoWindow.open(campusMap, marker);
        });

        renderedMarkers.push(marker);
    });
}

window.initCampusLiveMap = function () {
    const mapEl = document.getElementById("campusLiveMap");
    if (!mapEl || typeof google === "undefined") return;

    const center = window.CAMPUS_CENTER || { lat: 12.9716, lng: 77.5946 };

    campusMap = new google.maps.Map(mapEl, {
        center,
        zoom: 16,
        zoomControl: true,
        mapTypeControl: true,
        streetViewControl: true,
        fullscreenControl: true,
    });

    renderCampusMarkers();
};

document.addEventListener("DOMContentLoaded", () => {
    // Type filter buttons
    document.querySelectorAll(".cf-type-filter").forEach((btn) => {
        btn.addEventListener("click", () => {
            document.querySelectorAll(".cf-type-filter").forEach((b) => b.classList.remove("active"));
            btn.classList.add("active");
            selectedTypeFilter = btn.getAttribute("data-type") || "all";
            renderCampusMarkers();
        });
    });

    // Category filter dropdown
    const categorySelect = document.getElementById("mapCategoryFilter");
    if (categorySelect) {
        categorySelect.addEventListener("change", () => {
            selectedCategoryFilter = categorySelect.value;
            renderCampusMarkers();
        });
    }

    // One-time Get Current Location button (never continuous tracking)
    const locateBtn = document.getElementById("mapLocateMeBtn");
    const statusEl = document.getElementById("mapGeoStatus");

    if (locateBtn) {
        locateBtn.addEventListener("click", () => {
            if (!navigator.geolocation) {
                if (statusEl) statusEl.textContent = "Geolocation is not supported by your browser.";
                return;
            }
            if (statusEl) statusEl.textContent = "Requesting your current location...";

            navigator.geolocation.getCurrentPosition(
                (position) => {
                    const pos = {
                        lat: position.coords.latitude,
                        lng: position.coords.longitude,
                    };
                    if (statusEl) {
                        statusEl.textContent = `Centered on your current location (${pos.lat.toFixed(5)}, ${pos.lng.toFixed(5)}).`;
                    }
                    if (campusMap && typeof google !== "undefined") {
                        campusMap.setCenter(pos);
                        campusMap.setZoom(17);
                        if (userLocationMarker) {
                            userLocationMarker.setPosition(pos);
                        } else {
                            userLocationMarker = new google.maps.Marker({
                                position: pos,
                                map: campusMap,
                                title: "Your Current Location",
                                icon: "https://maps.google.com/mapfiles/ms/icons/blue-dot.png",
                            });
                        }
                    }
                },
                (error) => {
                    let message = "Unable to retrieve your location.";
                    if (error.code === error.PERMISSION_DENIED) {
                        message = "Location permission denied. You can still browse all campus markers manually.";
                    } else if (error.code === error.POSITION_UNAVAILABLE) {
                        message = "Location information is unavailable.";
                    } else if (error.code === error.TIMEOUT) {
                        message = "Location request timed out.";
                    }
                    if (statusEl) statusEl.textContent = message;
                },
                { enableHighAccuracy: true, timeout: 10000 }
            );
        });
    }
});
