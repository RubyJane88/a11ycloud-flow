"""
State-sensitive Contrast Checker (focus/hover states)

This helper briefly focuses each interactive element and checks the computed
foreground/background contrast when focused. It's a lightweight check for
demonstration; more sophisticated checks may simulate hover and test dynamic
styles in a full sweep.
"""

from typing import Dict, Optional

from selenium.webdriver.remote.webdriver import WebDriver


def _contrast_ratio(rgb1, rgb2):
    # Not used in Python; implementation lives in page script.
    return None


def check_state_sensitive_contrast(
    driver: WebDriver, selector: Optional[str] = None
) -> Dict:
    """
    Focus each interactive element and compute contrast for the focused state.
    Returns a dict with 'passed', 'failed', and 'issues'.
    """
    script = r"""
    function luminance(r,g,b){
        let a=[r,g,b].map(function(v){
            v = v/255;
            return v<=0.03928? v/12.92 : Math.pow((v+0.055)/1.055,2.4);
        });
        return 0.2126*a[0]+0.7152*a[1]+0.0722*a[2];
    }
    function contrast(rgb1, rgb2){
        const L1 = luminance(rgb1[0],rgb1[1],rgb1[2]);
        const L2 = luminance(rgb2[0],rgb2[1],rgb2[2]);
        const lighter = Math.max(L1,L2);
        const darker = Math.min(L1,L2);
        return (lighter+0.05)/(darker+0.05);
    }
    const selectors = ['a','button','input','textarea','select','[tabindex]'];
    const focusables = Array.from(document.querySelectorAll(selectors.join(',')));
    const failed = [];
    focusables.forEach(el => {
        try{
            el.focus();
            const style = window.getComputedStyle(el);
            const fg = style.color;
            const bg = style.backgroundColor;
            function toRgb(s){
                const m = s.match(/rgba?\((\d+),\s*(\d+),\s*(\d+)/);
                if(!m) return [255,255,255];
                return [parseInt(m[1]),parseInt(m[2]),parseInt(m[3])];
            }
            const fgRgb = toRgb(fg);
            const bgRgb = toRgb(bg);
            const ratio = contrast(fgRgb,bgRgb);
            if(ratio < 4.5){
                failed.push({tag: el.tagName.toLowerCase(), id: el.id||null, ratio: Math.round(ratio*100)/100});
            }
        }catch(e){ /* continue */ }
    });
    const issues = failed.length ? [{ issue: 'Low contrast on focused state', wcag: '1.4.3' }] : [];
    return { passed: [], failed: failed, issues: issues };
    """
    return driver.execute_script(script)


def assert_state_sensitive_contrast(
    driver: WebDriver, selector: Optional[str] = None
) -> None:
    results = check_state_sensitive_contrast(driver, selector)
    if results.get("failed"):
        sample = "\n".join(
            [
                f" - <{f.get('tag')}> id={f.get('id')} ratio={f.get('ratio')}"
                for f in results.get("failed", [])[:10]
            ]
        )
        raise AssertionError(f"State-sensitive contrast failures:\n{sample}")
