function initSlider(sliderId) {
    const slider = document.getElementById(sliderId);
    if (!slider) return;
    const slidesContainer = slider.querySelector('.slides');
    const slides = slidesContainer.querySelectorAll('.slide');
    let index = 0;
    const total = slides.length;
    if (total === 0) return;
    function showSlide(i) {
        i = (i + total) % total;
        slidesContainer.style.transform = `translateX(-${i * 100}%)`;
        index = i;
    }
    let interval = setInterval(() => showSlide(index + 1), 3000);
    const prevBtn = slider.querySelector('.prev');
    const nextBtn = slider.querySelector('.next');
    if (prevBtn) prevBtn.addEventListener('click', () => { clearInterval(interval); showSlide(index - 1); interval = setInterval(() => showSlide(index + 1), 3000); });
    if (nextBtn) nextBtn.addEventListener('click', () => { clearInterval(interval); showSlide(index + 1); interval = setInterval(() => showSlide(index + 1), 3000); });
    showSlide(0);
}