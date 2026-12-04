import {drawSharedMap} from './shared-map-view.js';
const data = JSON.parse(document.getElementById('mobile-map-data').textContent);
drawSharedMap('mobile-map', data);
