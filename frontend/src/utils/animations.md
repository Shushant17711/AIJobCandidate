# Animation System Documentation

This document describes the centralized animation system for the Resume Screening AI web application.

## Overview

All animations are configured using Framer Motion and follow consistent timing, easing, and performance standards. The animation system is designed to:

- Maintain 30+ FPS on all supported devices
- Respect user motion preferences (prefers-reduced-motion)
- Use hardware acceleration where appropriate
- Provide consistent visual feedback across the application

## Animation Standards

### Easing Functions

```typescript
easings = {
  easeOut: [0.0, 0.0, 0.2, 1],  // For entrances
  easeIn: [0.4, 0.0, 1, 1],      // For exits
  easeInOut: [0.4, 0.0, 0.2, 1], // For transitions
}
```

### Duration Standards

```typescript
durations = {
  fast: 0.15,      // 150ms - Hover effects, small changes
  normal: 0.3,     // 300ms - Component transitions
  slow: 0.5,       // 500ms - Page transitions, complex animations
  verySlow: 0.8,   // 800ms - Progress bars, score animations
}
```

## Animation Variants

### File Upload Animations

**fileUploadVariants**
- Fade-in and slide-up animation for uploaded files
- 50ms stagger between items
- Used in: `FileList` component

```tsx
<motion.div
  variants={fileUploadVariants}
  initial="hidden"
  animate="visible"
  exit="exit"
  custom={index}
>
```

### Candidate Card Animations

**candidateCardContainerVariants**
- Container for staggered card entrance
- 100ms delay between cards
- Used in: `ResultsView` component

**candidateCardVariants**
- Individual card entrance animation
- Fade-in with slide-up from 30px
- 400ms duration with ease-out

**candidateCardHover**
- Scale to 1.02 and lift by 4px
- 150ms duration
- Applied via `whileHover` prop

**candidateCardTap**
- Scale to 0.98
- Applied via `whileTap` prop

### Button Animations

**buttonHover**
- Standard button hover: scale to 1.05
- 150ms duration with ease-out
- Used on primary action buttons

**buttonTap**
- Button press: scale to 0.98
- Provides tactile feedback

**smallButtonHover**
- Icon button hover: scale to 1.1
- Used on remove buttons, close buttons

**smallButtonTap**
- Icon button press: scale to 0.9

### Progress Bar Animations

**progressBarTransition**
- Width transition: 300ms ease-out
- Scale pulse: 1s infinite for active state

**progressBarPulse**
- Scale animation: [1, 1.05, 1]
- Creates breathing effect during processing

**progressBarShimmer**
- Shimmer effect moving left to right
- 1.5s infinite linear animation

### Error Animations

**errorShakeVariants**
- Shake animation for error messages
- X-axis movement: [0, -10, 10, -10, 10, 0]
- 500ms total duration
- Fade-in with shake on appearance

### View Transition Animations

**viewTransitionVariants**
- Page/view transitions between upload, processing, results
- Entrance: fade-in with slide-up from 20px
- Exit: fade-out with slide-up by 20px
- 300ms duration

### Modal Animations

**modalBackdropVariants**
- Backdrop fade animation
- 300ms fade-in/out

**modalContentVariants**
- Modal content animation
- Scale from 0.9 to 1.0
- Slide-up from 20px
- 400ms duration with ease-out

### Loading Animations

**spinnerAnimation**
- Continuous rotation: 0° to 360°
- 2s duration, infinite repeat
- Linear easing

**pulseAnimation**
- Scale pulse: [1, 1.05, 1]
- 1s duration, infinite repeat
- Ease-in-out

### Score Animations

**scoreBarVariants**
- Progress bar fill for score displays
- 800ms duration with ease-out
- Accepts custom score value

### Fade Animations

**fadeInVariants**
- Simple fade-in animation
- 300ms duration

**fadeInUpVariants**
- Fade-in with slide-up from 10px
- 300ms duration with ease-out

### Stagger Animations

**staggerContainerVariants**
- Container for staggered children
- 100ms delay between children

**staggerItemVariants**
- Item animation for staggered lists
- Fade-in with slide from left

## Performance Optimizations

### Hardware Acceleration

All animated elements use CSS transforms and opacity for GPU acceleration:

```css
.motion-element {
  will-change: transform, opacity;
  transform: translateZ(0);
  backface-visibility: hidden;
  perspective: 1000px;
}
```

### Reduced Motion Support

The system respects user preferences for reduced motion:

```typescript
const getReducedMotion = () => {
  return window.matchMedia('(prefers-reduced-motion: reduce)').matches;
};
```

When reduced motion is preferred, animations are simplified to opacity-only transitions.

### Layout Optimization

```typescript
layoutTransition = {
  type: 'spring',
  stiffness: 500,
  damping: 30,
}
```

Use with `layoutId` prop for shared element transitions.

## Usage Examples

### File Upload Animation

```tsx
import { fileUploadVariants } from '../utils/animations';

<motion.div
  variants={fileUploadVariants}
  initial="hidden"
  animate="visible"
  exit="exit"
  custom={index}
>
  {/* File content */}
</motion.div>
```

### Button with Hover Effect

```tsx
import { buttonHover, buttonTap } from '../utils/animations';

<motion.button
  whileHover={buttonHover}
  whileTap={buttonTap}
>
  Click Me
</motion.button>
```

### Staggered List

```tsx
import { candidateCardContainerVariants, candidateCardVariants } from '../utils/animations';

<motion.div
  variants={candidateCardContainerVariants}
  initial="hidden"
  animate="visible"
>
  {items.map((item) => (
    <motion.div key={item.id} variants={candidateCardVariants}>
      {/* Item content */}
    </motion.div>
  ))}
</motion.div>
```

### Modal with Backdrop

```tsx
import { modalBackdropVariants, modalContentVariants } from '../utils/animations';

<AnimatePresence>
  {isOpen && (
    <motion.div
      variants={modalBackdropVariants}
      initial="hidden"
      animate="visible"
      exit="exit"
    >
      <motion.div
        variants={modalContentVariants}
        initial="hidden"
        animate="visible"
        exit="exit"
      >
        {/* Modal content */}
      </motion.div>
    </motion.div>
  )}
</AnimatePresence>
```

## Best Practices

1. **Always use centralized variants** instead of inline animation definitions
2. **Use custom prop** for dynamic values (e.g., stagger index, score values)
3. **Apply whileHover and whileTap** for interactive elements
4. **Use AnimatePresence** for exit animations
5. **Test with reduced motion** enabled to ensure accessibility
6. **Monitor performance** - animations should maintain 30+ FPS
7. **Use will-change sparingly** - only on elements that will definitely animate
8. **Prefer transform and opacity** over other properties for better performance

## Accessibility

- All animations respect `prefers-reduced-motion` media query
- Focus states are clearly visible for keyboard navigation
- Interactive elements have minimum 44x44px touch targets
- Color is not the only indicator of state changes

## Performance Targets

- **Frame Rate**: Maintain 30+ FPS on all animations
- **Animation Duration**: Keep most animations under 500ms
- **Stagger Delay**: Use 50-100ms between staggered items
- **GPU Acceleration**: Use transform and opacity for all animations
- **Layout Shifts**: Minimize layout recalculations during animations

## Testing

To test animations:

1. **Visual Testing**: Verify smooth transitions in browser
2. **Performance Testing**: Use Chrome DevTools Performance tab
3. **Accessibility Testing**: Enable reduced motion in OS settings
4. **Device Testing**: Test on mobile devices for performance
5. **Frame Rate**: Monitor FPS counter during animations

## Troubleshooting

### Janky Animations
- Check if animating layout properties (width, height, top, left)
- Use transform instead of position properties
- Reduce number of simultaneous animations
- Check for heavy JavaScript execution during animations

### Animations Not Working
- Verify Framer Motion is installed
- Check that variants are imported correctly
- Ensure initial/animate/exit props are set
- Verify AnimatePresence is used for exit animations

### Performance Issues
- Reduce animation complexity on mobile
- Use will-change sparingly
- Avoid animating many elements simultaneously
- Consider using CSS animations for simple cases
