document.addEventListener('DOMContentLoaded', function () {
    // Tab switching
    document.querySelectorAll('.tabbtn').forEach(function (btn) {
        btn.addEventListener('click', function () {
            document.querySelectorAll('.tabbtn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            const target = btn.getAttribute('data-target');
            document.querySelectorAll('.tabcontent').forEach(tc => tc.style.display = 'none');
            const el = document.getElementById(target);
            if (el) el.style.display = 'block';

            // If map tab activated, initialize map if not already
            if (target === 'map') {
                initRestaurantsMap();
            }
        });
    });

    // Simple accessible focus: ensure first tab shown
    const firstTab = document.querySelector('.tabbtn.active');
    if (firstTab) firstTab.click();

    // Map init (idempotent)
    let mapInitialized = false;
    window.initRestaurantsMap = function () {
        if (mapInitialized) return;
        mapInitialized = true;
        const mapEl = document.getElementById('restaurants-map');
        const infoEl = document.getElementById('map-info');
        if (!mapEl) return;

        if (!navigator.geolocation) {
            infoEl.innerText = 'Geolocation is not supported by your browser.';
            return;
        }

        infoEl.innerText = 'Locating… please allow location access.';

        navigator.geolocation.getCurrentPosition(function (pos) {
            const lat = pos.coords.latitude;
            const lon = pos.coords.longitude;
            infoEl.innerText = `Showing restaurants near you (within ~4 km).`;

            const map = L.map('restaurants-map').setView([lat, lon], 13);
            L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
                attribution: '&copy; OpenStreetMap contributors'
            }).addTo(map);

            // user marker
            L.circleMarker([lat, lon], { radius: 6, color: '#2a9d8f' }).addTo(map).bindPopup('You are here').openPopup();

            // draw radius
            L.circle([lat, lon], { radius: 4000, color: '#2a9d8f', weight: 1, fillOpacity: 0.02 }).addTo(map);

            // Overpass API query for restaurants within 4000m
            const query = `[out:json];(node[\"amenity\"=\"restaurant\"](around:4000,${lat},${lon});way[\"amenity\"=\"restaurant\"](around:4000,${lat},${lon});relation[\"amenity\"=\"restaurant\"](around:4000,${lat},${lon}););out center;`;
            const url = 'https://overpass-api.de/api/interpreter?data=' + encodeURIComponent(query);

            fetch(url)
                .then(r => r.json())
                .then(data => {
                    if (!data.elements || data.elements.length === 0) {
                        infoEl.innerText = 'No restaurants found within ~4 km.';
                        return;
                    }
                    const resultsEl = document.getElementById('restaurant-results');
                    resultsEl.innerHTML = '';
                    const listWrap = document.createElement('div');
                    listWrap.className = 'restaurant-list';

                    // helper: Haversine distance in km
                    function haversine(lat1, lon1, lat2, lon2) {
                        function toRad(x){return x*Math.PI/180;}
                        const R = 6371; // km
                        const dLat = toRad(lat2-lat1);
                        const dLon = toRad(lon2-lon1);
                        const a = Math.sin(dLat/2)*Math.sin(dLat/2) + Math.cos(toRad(lat1))*Math.cos(toRad(lat2))*Math.sin(dLon/2)*Math.sin(dLon/2);
                        const c = 2*Math.atan2(Math.sqrt(a), Math.sqrt(1-a));
                        return R*c;
                    }

                    let count = 0;
                    const markers = [];
                    // expose map variable so list items can interact
                    window.__soul_map = map;

                    data.elements.slice(0, 50).forEach(el => {
                        let latc = el.lat || (el.center && el.center.lat);
                        let lonc = el.lon || (el.center && el.center.lon);
                        if (!latc || !lonc) return;
                        const tags = el.tags || {};
                        const name = tags.name || tags['name:en'] || 'Restaurant';
                        const cuisine = tags.cuisine || '';
                        const phone = tags.phone || tags['contact:phone'] || tags['contact:mobile'] || tags.contact;
                        const website = tags.website || tags.url;
                        const addrParts = [tags['addr:housenumber'], tags['addr:street'], tags['addr:city'], tags['addr:postcode']].filter(Boolean);
                        const address = addrParts.join(', ');
                        const dist = haversine(lat, lon, latc, lonc);

                        const marker = L.marker([latc, lonc]).addTo(map);
                        const popupParts = [`<strong>${name}</strong>`];
                        if (cuisine) popupParts.push(`Cuisine: ${cuisine}`);
                        if (address) popupParts.push(`Address: ${address}`);
                        if (phone) popupParts.push(`Phone: <a href="tel:${phone}">${phone}</a>`);
                        if (website) popupParts.push(`Website: <a href="${website.startsWith('http')?website:'http://'+website}" target="_blank">Visit</a>`);
                        popupParts.push(`Distance: ${dist.toFixed(1)} km`);
                        marker.bindPopup(popupParts.join('<br/>'));

                        // list item
                        const item = document.createElement('div');
                        item.className = 'restaurant-item';
                        item.innerHTML = `<div class="restaurant-name">${name} <span class="restaurant-distance">${dist.toFixed(1)} km</span></div>`;
                        if (address) item.innerHTML += `<div class="restaurant-addr">${address}</div>`;
                        if (phone) item.innerHTML += `<div class="restaurant-phone"><a href="tel:${phone}">Call: ${phone}</a></div>`;
                        if (website) item.innerHTML += `<div class="restaurant-website"><a href="${website.startsWith('http')?website:'http://'+website}" target="_blank">Website</a></div>`;

                        item.addEventListener('click', function () {
                            window.__soul_map.setView([latc, lonc], 16);
                            marker.openPopup();
                        });

                        listWrap.appendChild(item);
                        markers.push(marker);
                        count += 1;
                    });

                    if (count === 0) {
                        infoEl.innerText = 'No restaurants found within ~4 km.';
                    } else {
                        infoEl.innerText = `Found ${count} restaurants within ~4 km. Click a marker or list item to view details.`;
                        resultsEl.appendChild(listWrap);
                    }
                })
                .catch(err => {
                    console.error(err);
                    infoEl.innerText = 'Could not fetch nearby restaurants (Overpass API error).';
                });

        }, function (err) {
            console.warn('Geolocation error', err);
            const infoEl = document.getElementById('map-info');
            if (infoEl) infoEl.innerText = 'Location unavailable. Allow location access and refresh to see nearby restaurants.';
        }, { enableHighAccuracy: true, timeout: 10000 });
    };

});
