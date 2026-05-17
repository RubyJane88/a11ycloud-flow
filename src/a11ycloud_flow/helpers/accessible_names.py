"""
Accessible Names Helper - WCAG 2.1/2.2 4.1.2

Checks that all interactive elements have accessible names
using Selenium's execute_script().
"""

from selenium.webdriver.remote.webdriver import WebDriver
from typing import Dict, Optional, Sequence


def check_accessible_names(
    driver: WebDriver,
    selector: Optional[str] = None,
    excludes: Optional[Sequence[str]] = None,
) -> Dict:
    """
    Verify all interactive elements have accessible names.
    
    WCAG 2.1/2.2 4.1.2: Name, Role, Value
    
    Args:
        driver: Selenium WebDriver instance
        selector: Optional CSS selector to scope the check
        
    Returns:
        Dict with 'passed', 'failed', and 'issues' lists
    """
    script = """
    function getAccessibleName(element) {
        // 1. aria-labelledby
        const labelledBy = element.getAttribute('aria-labelledby');
        if (labelledBy) {
            const labels = labelledBy.split(' ')
                .map(id => document.getElementById(id))
                .filter(el => el)
                .map(el => el.textContent.trim())
                .join(' ');
            if (labels) return labels;
        }
        
        // 2. aria-label
        const ariaLabel = element.getAttribute('aria-label');
        if (ariaLabel && ariaLabel.trim()) return ariaLabel.trim();
        
        // 3. <label> element
        if (element.id) {
            const label = document.querySelector(`label[for="${element.id}"]`);
            if (label) return label.textContent.trim();
        }
        
        // 4. Text content (buttons, links)
        const textContent = element.textContent.trim();
        if (textContent) return textContent;
        
        // 5. alt text (images)
        const alt = element.getAttribute('alt');
        if (alt && alt.trim()) return alt.trim();
        
        // 6. value (submit buttons)
        if (element.tagName === 'INPUT' && 
            ['submit', 'button'].includes(element.type)) {
            return element.value || '';
        }
        
        return '';
    }
    
    const scope = arguments[0] 
        ? document.querySelector(arguments[0]) 
        : document;
    const excludeSelectors = arguments[1] || [];
    
    if (!scope) return { error: 'Selector not found' };
    
    const interactiveSelectors = [
        'a[href]', 'button', 'input:not([type="hidden"])',
        'select', 'textarea', '[role="button"]', '[role="link"]'
    ];
    
    const elements = scope.querySelectorAll(interactiveSelectors.join(','));
    const results = { passed: [], failed: [], issues: [] };
    
    elements.forEach(el => {
        if (excludeSelectors.length && excludeSelectors.some(sel => el.matches(sel))) {
            return;
        }
        const name = getAccessibleName(el);
        const info = {
            tag: el.tagName.toLowerCase(),
            id: el.id || null,
            accessibleName: name,
            outerHTML: el.outerHTML.substring(0, 100)
        };
        
        if (name) {
            results.passed.push(info);
        } else {
            results.failed.push(info);
            results.issues.push({
                element: info,
                issue: 'Missing accessible name',
                wcag: 'WCAG 2.1/2.2 4.1.2',
                impact: 'critical'
            });
        }
    });
    
    return results;
    """
    return driver.execute_script(script, selector, list(excludes) if excludes else [])


def assert_all_interactive_elements_named(
    driver: WebDriver,
    selector: Optional[str] = None,
    excludes: Optional[Sequence[str]] = None,
):
    """
    Assertion that fails if any elements lack accessible names.
    
    Raises:
        AssertionError: If elements without names are found
    """
    results = check_accessible_names(driver, selector, excludes=excludes)
    
    if results.get('error'):
        raise ValueError(f"Selector error: {results['error']}")
    
    if results['failed']:
        failed_list = "\n".join([
            f"  - <{el['tag']}> {el['outerHTML'][:60]}..."
            for el in results['failed'][:5]
        ])
        raise AssertionError(
            f"Found {len(results['failed'])} elements without accessible names:\n"
            f"{failed_list}"
        )