const CART_KEY = "kobo-cart";

function loadCart() {
    try {
        return JSON.parse(localStorage.getItem(CART_KEY)) || [];
    } catch(e) {
        return [];
    }
}

let cart = loadCart();

function saveCart() {
    localStorage.setItem(CART_KEY, JSON.stringify(cart));
    updateBadge();
}

function cartCount() {
    return cart.reduce((sum, item) => sum + item.qty, 0);
}

function cartTotal() {
    return cart.reduce((sum, item) => sum + item.product.price * item.qty, 0);
}

function updateBadge() {
    const n = cartCount();
    document.querySelectorAll(".js-cart-count").forEach(badge => {
    badge.textContent = n;
    badge.classList.toggle("hidden", n === 0);
    });    
}

function addToCart(product) {
    const slim ={
        id: product.id,
        name: product.name,
        price: product.price,
        image: product.image,
        stock: product.stock,
    };
    const limit = slim.stock ?? 99;
    const existing = cart.find(i => i.product.id === slim.id);
    if (existing) {
        if (existing.qty < limit) existing.qty++;
    } else{
        cart.push({ product: slim, qty: 1});
    }
    saveCart();
}

function changeQty(id, delta) {
    const item = cart.find(i => i.product.id === id);
    if(!item) return;
    item.qty +=delta;
    if (item.qty > item.product.stock) item.qty = item.product.stock;
    if (item.qty < 1) cart = cart.filter(i => i.product.id !== id);
    saveCart();
}

function removeItem(id) {
    cart = cart.filter(i => i.product.id !== id);
    saveCart();
}

function clearCart() {
    cart = [];
    saveCart();
}

const money = n =>  "₦" + n.toLocaleString();

updateBadge();