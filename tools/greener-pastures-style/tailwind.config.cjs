// From this directory: npm install --no-save tailwindcss@3.4.17 @tailwindcss/forms@0.5.10 @tailwindcss/container-queries@0.1.1
// Then: npx tailwindcss -c tailwind.config.cjs -o ../../greener-pastures/layout.css --minify
module.exports = {
    content: {relative: true, files: ["../../greener-pastures/index.html", "../../greener-pastures/*.js"]},
    plugins: [require("@tailwindcss/forms"), require("@tailwindcss/container-queries")],
    darkMode: "class",
    theme: {
        extend: {
            "colors": {
                "on-tertiary-fixed-variant": "#45492e",
                "primary-fixed-dim": "#a4d1b7",
                "background": "#f9faf6",
                "outline-variant": "#c1c8c2",
                "on-secondary-container": "#5c6947",
                "surface-tint": "#3d6752",
                "on-surface-variant": "#414943",
                "forest-darker": "#023d28",
                "inverse-primary": "#a4d1b7",
                "surface-container-low": "#f3f4f0",
                "secondary-fixed": "#d9e8be",
                "on-tertiary-fixed": "#1a1d07",
                "tertiary-container": "#252911",
                "on-tertiary": "#ffffff",
                "surface-container-lowest": "#ffffff",
                "error": "#ba1a1a",
                "on-error-container": "#93000a",
                "on-secondary": "#ffffff",
                "surface-dim": "#d9dad7",
                "surface": "#fefae0",
                "inverse-surface": "#2f312f",
                "on-primary-container": "#6d9881",
                "surface-variant": "#e2e3df",
                "secondary-container": "#d9e8be",
                "tertiary": "#101402",
                "olive": "#e9edc9",
                "on-background": "#1a1c1a",
                "secondary": "#566342",
                "on-secondary-fixed-variant": "#3e4b2c",
                "on-tertiary-container": "#8d9171",
                "primary-container": "#002e1d",
                "surface-container-high": "#e8e8e5",
                "on-error": "#ffffff",
                "on-surface": "#1a1c1a",
                "surface-container": "#f2efd5",
                "sage": "#ccd5ae",
                "surface-bright": "#f9faf6",
                "primary": "#00170c",
                "secondary-fixed-dim": "#bdcca4",
                "surface-container-highest": "#e2e3df",
                "inverse-on-surface": "#f0f1ee",
                "tertiary-fixed-dim": "#c5c9a6",
                "on-secondary-fixed": "#141f05",
                "outline": "#717973",
                "primary-fixed": "#bfedd3",
                "on-primary": "#ffffff",
                "moss-accent": "#a3b18a",
                "on-primary-fixed-variant": "#254f3b",
                "error-container": "#ffdad6",
                "tertiary-fixed": "#e2e6c1",
                "on-primary-fixed": "#002114"
            },
            "borderRadius": {
                "DEFAULT": "0.25rem",
                "lg": "0.5rem",
                "xl": "0.75rem",
                "full": "9999px"
            },
            "spacing": {
                "section-overlap": "-3rem",
                "gutter": "2rem",
                "margin-mobile": "1.5rem",
                "max-width": "1400px",
                "section-radius": "5rem"
            },
            "fontFamily": {
                "editorial-italic": ["Instrument Serif"],
                "body-lg": ["Inter"],
                "display-xl": ["Instrument Serif"],
                "headline-lg-mobile": ["Instrument Serif"],
                "headline-lg": ["Instrument Serif"],
                "body-md": ["Inter"],
                "eyebrow": ["Inter"]
            },
            "fontSize": {
                "editorial-italic": ["48px", { "lineHeight": "1.2", "fontWeight": "400", "fontStyle": "italic" }],
                "body-lg": ["20px", { "lineHeight": "32px", "fontWeight": "300" }],
                "display-xl": ["120px", { "lineHeight": "100px", "letterSpacing": "-0.03em", "fontWeight": "400" }],
                "headline-lg-mobile": ["42px", { "lineHeight": "44px", "letterSpacing": "-0.02em", "fontWeight": "400" }],
                "headline-lg": ["64px", { "lineHeight": "64px", "letterSpacing": "-0.02em", "fontWeight": "400" }],
                "body-md": ["16px", { "lineHeight": "26px", "fontWeight": "400" }],
                "eyebrow": ["11px", { "lineHeight": "16px", "letterSpacing": "0.35em", "fontWeight": "600", "textTransform": "uppercase" }]
            }
        }
    }
};
