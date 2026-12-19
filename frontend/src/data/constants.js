export const FALLBACK_STYLES = [
  {
    id: '3d_cartoon',
    name: '3D Cartoon Animation',
    description: 'Pixar-inspired glossy 3D characters, soft volumetric lighting, and expressive faces.',
    accent: '#8b5cf6',
    gradient: 'linear-gradient(135deg, #6366f1 0%, #a855f7 55%, #ec4899 100%)',
    emoji: '🎬',
  },
  {
    id: 'fairytale',
    name: 'Fairytale Animation',
    description: 'Enchanted castles, glowing fireflies, dreamy pastel skies, and magical storybook charm.',
    accent: '#ec4899',
    gradient: 'linear-gradient(135deg, #818cf8 0%, #f472b6 55%, #fde047 100%)',
    emoji: '🏰',
  },
  {
    id: 'cute_kids',
    name: "Cute Children's Cartoon",
    description: 'Adorable rounded chibi characters, bright cheerful colours, and playful shapes.',
    accent: '#38bdf8',
    gradient: 'linear-gradient(135deg, #38bdf8 0%, #34d399 55%, #facc15 100%)',
    emoji: '🧸',
  },
  {
    id: 'storybook',
    name: 'Storybook Animation',
    description: 'Hand-painted watercolour picture book art with warm golden hour lighting.',
    accent: '#f59e0b',
    gradient: 'linear-gradient(135deg, #f59e0b 0%, #fb923c 55%, #fef08a 100%)',
    emoji: '📖',
  },
  {
    id: '2d_cartoon',
    name: '2D Cartoon',
    description: 'Clean cel-shaded animation with bold lines, lively poses, and TV-show energy.',
    accent: '#3b82f6',
    gradient: 'linear-gradient(135deg, #3b82f6 0%, #06b6d4 55%, #8b5cf6 100%)',
    emoji: '🎨',
  },
  {
    id: 'fantasy',
    name: 'Fantasy Animation',
    description: 'Floating islands, glowing crystals, enchanted forests, and brave young heroes.',
    accent: '#6366f1',
    gradient: 'linear-gradient(135deg, #4c1d95 0%, #0ea5e9 55%, #ec4899 100%)',
    emoji: '✨',
  },
  {
    id: 'indian_village',
    name: 'Indian Village Cartoon Style',
    description: 'Sunlit banyan trees, terracotta huts, marigold garlands, and Panchatantra warmth.',
    accent: '#f97316',
    gradient: 'linear-gradient(135deg, #f97316 0%, #eab308 55%, #22c55e 100%)',
    emoji: '🌴',
  },
]

export const FALLBACK_LANGUAGES = [
  { code: 'en', name: 'English', native_name: 'English' },
  { code: 'hi', name: 'Hindi', native_name: 'हिन्दी' },
  { code: 'kn', name: 'Kannada', native_name: 'ಕನ್ನಡ' },
  { code: 'mr', name: 'Marathi', native_name: 'मराठी' },
  { code: 'ta', name: 'Tamil', native_name: 'தமிழ்' },
  { code: 'te', name: 'Telugu', native_name: 'తెలుగు' },
  { code: 'ml', name: 'Malayalam', native_name: 'മലയാളം' },
  { code: 'bn', name: 'Bengali', native_name: 'বাংলা' },
  { code: 'gu', name: 'Gujarati', native_name: 'ગુજરાતી' },
  { code: 'pa', name: 'Punjabi', native_name: 'ਪੰਜਾਬੀ' },
  { code: 'ur', name: 'Urdu', native_name: 'اردو' },
  { code: 'or', name: 'Odia', native_name: 'ଓଡ଼ିଆ' },
]

export const FALLBACK_RATIOS = [
  { id: '16:9', label: '16:9 Landscape', sub: 'YouTube & TV' },
  { id: '9:16', label: '9:16 Vertical', sub: 'Shorts & Reels' },
  { id: '1:1', label: '1:1 Square', sub: 'Instagram Feed' },
]

export const FALLBACK_DURATIONS = [15, 30, 60]

export const FALLBACK_MOODS = [
  { id: 'playful', name: 'Playful Marimba' },
  { id: 'fairytale', name: 'Fairytale Music Box' },
  { id: 'village_flute', name: 'Village Breeze' },
  { id: 'calm_lullaby', name: 'Bedtime Lullaby' },
  { id: 'adventure', name: 'Cheerful Adventure' },
]

export const EXAMPLE_PROMPTS = [
  {
    id: 'panchatantra_crow',
    category: 'Panchatantra-Style',
    title: 'The Clever Crow & Clay Pot',
    prompt: 'A thirsty crow named Kavi in a sunny Indian village discovers a clay pot with very little water and drops colorful pebbles inside until the water rises.',
    style: 'indian_village',
    music_mood: 'village_flute',
  },
  {
    id: 'honest_woodcutter',
    category: 'Kids Moral Story',
    title: 'The Honest Woodcutter',
    prompt: 'A kind woodcutter named Arjun loses his iron axe in a sparkling forest river. A river fairy offers him golden and silver axes, but he honestly chooses only his own.',
    style: 'fairytale',
    music_mood: 'fairytale',
  },
  {
    id: 'sharing_elephant',
    category: 'Kids Moral Story',
    title: 'Gaju Learns to Share',
    prompt: 'Gaju the playful baby elephant finds a basket of sweet mangoes in the jungle and learns that sharing with his rabbit and monkey friends brings twice the joy.',
    style: '3d_cartoon',
    music_mood: 'playful',
  },
  {
    id: 'water_cycle_adventure',
    category: 'Educational Cartoon',
    title: "Pip the Raindrop's Journey",
    prompt: 'Pip, a smiling little raindrop, travels from a sunny blue ocean up into a fluffy cloud, rains down onto a green farm, and teaches kids how the water cycle works.',
    style: 'cute_kids',
    music_mood: 'adventure',
  },
  {
    id: 'tortoise_hare_remake',
    category: 'Panchatantra-Style',
    title: "Tara's Steady Race",
    prompt: 'Fast rabbit Rocky laughs at slow tortoise Tara before a forest race. Rocky naps under a banyan tree while Tara keeps walking steadily to cross the finish line.',
    style: 'storybook',
    music_mood: 'playful',
  },
  {
    id: 'starlight_firefly',
    category: 'Fantasy Adventure',
    title: 'Lumi the Brave Firefly',
    prompt: 'Lumi, a tiny firefly with a dimmer glow than the others, guides a lost baby deer safely home through the magical glowing night forest.',
    style: 'fantasy',
    music_mood: 'calm_lullaby',
  },
]

export const STYLE_GRADIENTS = Object.fromEntries(
  FALLBACK_STYLES.map((s) => [s.id, s.gradient])
)

export const STYLE_EMOJIS = Object.fromEntries(
  FALLBACK_STYLES.map((s) => [s.id, s.emoji])
)
