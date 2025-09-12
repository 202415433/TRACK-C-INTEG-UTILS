# ===========================================
# File: shared/styles/animations.py
# Purpose: Animations et transitions Track-C
# ===========================================

class AnimationLibrary:
    """Bibliothèque d'animations pour Track-C"""
    
    @staticmethod
    def generate_animations_css() -> str:
        """Génère le CSS des animations"""
        return """
/* Animations Track-C */

/* Fade animations */
@keyframes tc-fade-in {
  from { opacity: 0; }
  to { opacity: 1; }
}

@keyframes tc-fade-out {
  from { opacity: 1; }
  to { opacity: 0; }
}

.tc-fade-in {
  animation: tc-fade-in 0.3s ease-in-out;
}

.tc-fade-out {
  animation: tc-fade-out 0.3s ease-in-out;
}

/* Slide animations */
@keyframes tc-slide-in-right {
  from { transform: translateX(100%); }
  to { transform: translateX(0); }
}

@keyframes tc-slide-in-left {
  from { transform: translateX(-100%); }
  to { transform: translateX(0); }
}

.tc-slide-in-right {
  animation: tc-slide-in-right 0.3s ease-out;
}

.tc-slide-in-left {
  animation: tc-slide-in-left 0.3s ease-out;
}

/* Scale animations */
@keyframes tc-scale-in {
  from { transform: scale(0.9); opacity: 0; }
  to { transform: scale(1); opacity: 1; }
}

.tc-scale-in {
  animation: tc-scale-in 0.2s ease-out;
}

/* Spinner animation */
@keyframes tc-spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.tc-spinner {
  display: inline-block;
  width: 1rem;
  height: 1rem;
  border: 2px solid transparent;
  border-top: 2px solid currentColor;
  border-radius: 50%;
  animation: tc-spin 1s linear infinite;
}

/* Hover effects */
.tc-hover-lift {
  transition: transform 0.2s ease;
}

.tc-hover-lift:hover {
  transform: translateY(-2px);
}

.tc-hover-scale {
  transition: transform 0.2s ease;
}

.tc-hover-scale:hover {
  transform: scale(1.05);
}
"""
