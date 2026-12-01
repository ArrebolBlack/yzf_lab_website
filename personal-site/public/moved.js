const newAddress = new URL(document.querySelector('link[rel="canonical"]').href);
if (newAddress.protocol === 'file:') newAddress.pathname += 'index.html';
newAddress.search = window.location.search;
newAddress.hash = window.location.hash;
window.location.replace(newAddress.href);
