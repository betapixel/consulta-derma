document.addEventListener('DOMContentLoaded', () => {
    // Parallax effect for the hero section
    const hero = document.querySelector('.hero');
    window.addEventListener('scroll', () => {
        const scrollPosition = window.pageYOffset;
        hero.style.backgroundPositionY = scrollPosition * 0.7 + 'px';
    });

    // Add a class to the body when the page is loaded
    document.body.classList.add('loaded');
});
