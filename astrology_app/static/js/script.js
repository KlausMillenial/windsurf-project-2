document.addEventListener('DOMContentLoaded', function() {
    const birthForm = document.getElementById('birthForm');
    const resultsSection = document.getElementById('results');
    const resetBtn = document.getElementById('resetBtn');

    // Set default date to today
    const today = new Date().toISOString().split('T')[0];
    document.getElementById('birthDate').value = today;

    // Form submission
    birthForm.addEventListener('submit', function(e) {
        e.preventDefault();
        
        const birthDate = document.getElementById('birthDate').value;
        const birthTime = document.getElementById('birthTime').value;
        const birthPlace = document.getElementById('birthPlace').value;

        // Show loading state
        const submitBtn = birthForm.querySelector('button[type="submit"]');
        const originalBtnText = submitBtn.innerHTML;
        submitBtn.disabled = true;
        submitBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>Calculating...';

        // Send data to server
        fetch('/calculate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                birth_date: birthDate,
                birth_time: birthTime,
                birth_place: birthPlace
            })
        })
        .then(response => {
            if (!response.ok) {
                return response.json().then(err => { throw new Error(err.error || 'Network response was not ok'); });
            }
            return response.json();
        })
        .then(data => {
            // Display results
            displayResults(data);
            resultsSection.style.display = 'block';
            
            // Scroll to results
            setTimeout(() => {
                resultsSection.scrollIntoView({ behavior: 'smooth' });
            }, 100);
        })
        .catch(error => {
            console.error('Error:', error);
            alert('An error occurred: ' + error.message);
        })
        .finally(() => {
            // Reset button state
            submitBtn.disabled = false;
            submitBtn.innerHTML = originalBtnText;
        });
    });

    // Reset form
    resetBtn.addEventListener('click', function() {
        birthForm.reset();
        resultsSection.style.display = 'none';
        window.scrollTo({ top: 0, behavior: 'smooth' });
    });

    // Display results function
    function displayResults(data) {
        // Western Astrology
        document.getElementById('sunSign').textContent = 
            `${data.western.sun_sign.symbol} ${data.western.sun_sign.name} (${data.western.sun_sign.element})`;
            
        document.getElementById('moonSign').textContent = 
            `${data.western.moon_sign.symbol} ${data.western.moon_sign.name} (${data.western.moon_sign.element})`;
            
        document.getElementById('ascendant').textContent = 
            `${data.western.ascendant.symbol} ${data.western.ascendant.name} (${data.western.ascendant.element})`;
            
        document.getElementById('westernInterpretation').textContent = data.western.interpretation;

        // Saju
        document.getElementById('yearPillar').textContent = data.saju.year_pillar;
        document.getElementById('monthPillar').textContent = data.saju.month_pillar;
        document.getElementById('dayPillar').textContent = data.saju.day_pillar;
        document.getElementById('hourPillar').textContent = data.saju.hour_pillar;
        document.getElementById('sajuInterpretation').textContent = data.saju.interpretation;

        // Zi Wei Dou Shu
        document.getElementById('mainPalace').textContent = data.ziwei.main_palace;
        document.getElementById('luckyStar').textContent = data.ziwei.lucky_star;
        document.getElementById('ziweiInterpretation').textContent = data.ziwei.interpretation;
    }

    // Add animation to elements when they come into view
    const animateOnScroll = function() {
        const elements = document.querySelectorAll('.card, .btn, h1, h2, h3, p');
        
        elements.forEach(element => {
            const elementPosition = element.getBoundingClientRect().top;
            const windowHeight = window.innerHeight;
            
            if (elementPosition < windowHeight - 50) {
                element.classList.add('fade-in');
            }
        });
    };

    // Run once on page load
    animateOnScroll();
    
    // Run on scroll
    window.addEventListener('scroll', animateOnScroll);
});
