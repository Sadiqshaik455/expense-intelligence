if ("serviceWorker" in navigator) {
    window.addEventListener("load", () => {
        navigator.serviceWorker.register("/sw.js").catch((error) => {
            console.error("Service worker registration failed:", error);
        });
    });
}

const pwaDatabase = indexedDB.open("spendwise-mobile", 1);
pwaDatabase.onupgradeneeded = () => {
    pwaDatabase.result.createObjectStore("app", { keyPath: "key" });
};
pwaDatabase.onsuccess = () => {
    const transaction = pwaDatabase.result.transaction("app", "readwrite");
    transaction.objectStore("app").put({
        key: "installed-app",
        value: "SpendWise PWA",
        updatedAt: new Date().toISOString()
    });
};

let installPrompt = null;
window.addEventListener("beforeinstallprompt", (event) => {
    event.preventDefault();
    installPrompt = event;
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = "Install SpendWise";
    button.style.cssText = "position:fixed;right:16px;bottom:16px;z-index:9999;padding:12px 16px;border:0;border-radius:10px;background:#7058e8;color:white;font-weight:700;box-shadow:0 8px 24px #7058e855";
    button.addEventListener("click", async () => {
        button.remove();
        installPrompt.prompt();
        await installPrompt.userChoice;
        installPrompt = null;
    });
    document.body.appendChild(button);
});
