(function() {
    const STORAGE_KEY = 'eticaret_sepet';

    function sepettenOku() {
        try {
            const veri = localStorage.getItem(STORAGE_KEY);
            return veri ? JSON.parse(veri) : [];
        } catch (e) {
            return [];
        }
    }

    function sepeteYaz(sepet) {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(sepet));
        sayaciGuncelle();
    }

    function sayaciGuncelle() {
        const sepet = sepettenOku();
        const toplamAdet = sepet.reduce((toplam, item) => toplam + item.adet, 0);
        const sayacEl = document.getElementById('sepet-sayac');
        if (sayacEl) {
            sayacEl.textContent = toplamAdet;
        }
    }

    function toastGoster(mesaj) {
        let toast = document.getElementById('sepet-toast');
        if (!toast) {
            toast = document.createElement('div');
            toast.id = 'sepet-toast';
            toast.style.cssText = 'position: fixed; top: 85px; right: 24px; background: #121224; color: #00f5d4; border: 1px solid #00f5d4; padding: 12px 20px; border-radius: 8px; z-index: 9999; opacity: 0; transition: opacity 0.3s ease; font-family: sans-serif; font-weight: 600; box-shadow: 0 6px 20px rgba(0, 245, 212, 0.2); pointer-events: none;';
            document.body.appendChild(toast);
        }
        
        toast.textContent = mesaj;
        toast.style.opacity = '1';

        if (window._toastTimeout) {
            clearTimeout(window._toastTimeout);
        }

        window._toastTimeout = setTimeout(() => {
            toast.style.opacity = '0';
        }, 3000);
    }

    window.sepeteEkle = function(urun, adet = 1) {
        let sepet = sepettenOku();
        const mevcutIndex = sepet.findIndex(item => item.id === urun.id);

        if (mevcutIndex > -1) {
            const yeniAdet = sepet[mevcutIndex].adet + adet;
            sepet[mevcutIndex].adet = Math.min(yeniAdet, urun.stok);
        } else {
            sepet.push({
                id: urun.id,
                ad: urun.ad,
                fiyat: urun.fiyat,
                gorsel: urun.gorsel,
                adet: Math.min(adet, urun.stok),
                stok: urun.stok
            });
        }

        sepeteYaz(sepet);
        toastGoster("Ürün sepete eklendi!");
        if (typeof window.onSepetGuncellendi === 'function') {
            window.onSepetGuncellendi();
        }
    };

    window.adetDegistir = function(id, delta) {
        let sepet = sepettenOku();
        const mevcutIndex = sepet.findIndex(item => item.id === id);

        if (mevcutIndex > -1) {
            const yeniAdet = sepet[mevcutIndex].adet + delta;
            
            if (yeniAdet <= 0) {
                sepet.splice(mevcutIndex, 1);
            } else {
                sepet[mevcutIndex].adet = Math.min(yeniAdet, sepet[mevcutIndex].stok);
            }

            sepeteYaz(sepet);
            if (typeof window.onSepetGuncellendi === 'function') {
                window.onSepetGuncellendi();
            }
        }
    };

    window.urunuSil = function(id) {
        let sepet = sepettenOku();
        sepet = sepet.filter(item => item.id !== id);
        sepeteYaz(sepet);
        if (typeof window.onSepetGuncellendi === 'function') {
            window.onSepetGuncellendi();
        }
    };

    window.sepetiTemizle = function() {
        localStorage.removeItem(STORAGE_KEY);
        sayaciGuncelle();
        if (typeof window.onSepetGuncellendi === 'function') {
            window.onSepetGuncellendi();
        }
    };

    window.sepetiGetir = function() {
        return sepettenOku();
    };

    document.addEventListener('DOMContentLoaded', () => {
        sayaciGuncelle();
    });
})();