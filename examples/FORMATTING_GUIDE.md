# Python String Formatting Guide for Financial Data

This guide shows how to create nicely formatted tables like the ones in the company-analyzer examples.

## Basic Formatting Syntax

Python f-strings use this syntax: `f"{variable:format_spec}"`

### Alignment

```python
# Left-aligned (default for strings)
f"{text:<20}"     # "Apple               " (20 chars wide)

# Right-aligned (default for numbers)
f"{text:>20}"     # "               Apple" (20 chars wide)

# Center-aligned
f"{text:^20}"     # "       Apple        " (20 chars wide)
```

### Number Formatting

```python
value = 1234567.89

# Decimal places
f"{value:.2f}"      # "1234567.89" (2 decimal places)
f"{value:.0f}"      # "1234568" (no decimals, rounded)

# Thousands separator
f"{value:,.2f}"     # "1,234,567.89"
f"{value:,.0f}"     # "1,234,568"

# Percentage
f"{0.1234:.2%}"     # "12.34%"
f"{0.1234:.1%}"     # "12.3%"

# Show sign
f"{value:+.2f}"     # "+1234567.89"
f"{-value:+.2f}"    # "-1234567.89"

# Combined: right-aligned, thousands separator, 2 decimals
f"{value:>15,.2f}"  # "  1,234,567.89"
```

## Creating Tables

### Simple Table

```python
print(f"{'Name':<15} {'Value':>10}")
print("-" * 27)
print(f"{'Revenue':<15} ${1234567:>9,.0f}")
print(f"{'Net Income':<15} ${234567:>9,.0f}")
```

Output:
```
Name                 Value
---------------------------
Revenue          $1,234,567
Net Income         $234,567
```

### Performance Table

```python
# Header
print(f"{'Period':<12} {'Return':>10} {'Status':>10}")
print("-" * 35)

# Data rows
returns = {'1y': 0.1234, '5y': 0.8765}
for period, ret in returns.items():
    status = "✓" if ret > 0 else "✗"
    print(f"{period:<12} {ret:>9.2%} {status:>10}")
```

Output:
```
Period           Return     Status
-----------------------------------
1y                12.34%          ✓
5y                87.65%          ✓
```

## Real-World Example: Stock Performance

```python
def print_performance_table(stock_returns, sp500_returns):
    """Print stock vs S&P 500 performance."""
    
    # Header
    print(f"{'Period':<12} {'Stock':>10} {'S&P 500':>10} {'Diff':>10}")
    print("-" * 45)
    
    # Data
    for period in ['1d', '1w', '1m', '1y']:
        stock = stock_returns[period]
        sp500 = sp500_returns[period]
        diff = stock - sp500
        
        # Add visual indicator
        indicator = " ✓" if diff > 0 else " ✗"
        
        print(f"{period:<12} {stock:>9.2%} {sp500:>9.2%} {diff:>+9.2%}{indicator}")

# Usage
stock_returns = {'1d': 0.0154, '1w': 0.0344, '1m': 0.0694, '1y': 0.0810}
sp500_returns = {'1d': 0.0072, '1w': 0.0113, '1m': 0.0059, '1y': 0.1428}

print_performance_table(stock_returns, sp500_returns)
```

Output:
```
Period            Stock    S&P 500       Diff
---------------------------------------------
1d                1.54%      0.72%     +0.81% ✓
1w                3.44%      1.13%     +2.31% ✓
1m                6.94%      0.59%     +6.35% ✓
1y                8.10%     14.28%     -6.18% ✗
```

## Unicode Characters for Visual Indicators

```python
# Common indicators
"✓"  # Checkmark (good)
"✗"  # X mark (bad)
"⚠"  # Warning
"~"  # Tilde (neutral)
"→"  # Arrow
"↑"  # Up arrow
"↓"  # Down arrow
"•"  # Bullet point
"─"  # Horizontal line
"│"  # Vertical line
```

## Tips for Jupyter Notebooks

1. **Use monospace font**: Tables look best in monospace fonts (default in code cells)

2. **Test column widths**: Adjust widths to fit your data
   ```python
   # Too narrow
   f"{value:>5,.0f}"   # "1,234" might overflow
   
   # Better
   f"{value:>10,.0f}"  # "  1,234,567"
   ```

3. **Align numbers right**: Makes them easier to compare
   ```python
   # Bad
   f"{value:<10,.0f}"  # "1,234     "
   
   # Good
   f"{value:>10,.0f}"  # "     1,234"
   ```

4. **Use consistent decimals**: Pick 0, 1, or 2 decimals and stick with it
   ```python
   # Consistent
   f"{0.1234:.2%}"  # "12.34%"
   f"{0.5678:.2%}"  # "56.78%"
   ```

## Complete Example Function

```python
def print_financial_summary(metrics):
    """Print a nicely formatted financial summary."""
    
    print("\n" + "="*60)
    print("FINANCIAL SUMMARY")
    print("="*60)
    
    # Section 1: Revenue & Profitability
    print(f"\n{'Metric':<25} {'Value':>15} {'Margin':>10}")
    print("-" * 52)
    
    revenue = metrics['revenue']
    net_income = metrics['net_income']
    margin = net_income / revenue if revenue else 0
    
    print(f"{'Revenue':<25} ${revenue:>13,.0f}")
    print(f"{'Net Income':<25} ${net_income:>13,.0f} {margin:>9.1%}")
    
    # Section 2: Returns
    print(f"\n{'Return Metric':<25} {'Value':>15}")
    print("-" * 42)
    
    roe = metrics['roe']
    roa = metrics['roa']
    
    print(f"{'Return on Equity (ROE)':<25} {roe:>14.2%}")
    print(f"{'Return on Assets (ROA)':<25} {roa:>14.2%}")
    
    # Section 3: Leverage
    print(f"\n{'Leverage Metric':<25} {'Value':>15}")
    print("-" * 42)
    
    debt_to_equity = metrics['debt_to_equity']
    status = "✓ Conservative" if debt_to_equity < 0.5 else "⚠ High"
    
    print(f"{'Debt/Equity Ratio':<25} {debt_to_equity:>13.2f}x {status}")
    
    print("="*60)
```

## Quick Reference

| Format | Example | Output |
|--------|---------|--------|
| `{:<10}` | `f"{'Hi':<10}"` | `"Hi        "` |
| `{:>10}` | `f"{'Hi':>10}"` | `"        Hi"` |
| `{:.2f}` | `f"{3.14159:.2f}"` | `"3.14"` |
| `{:,.0f}` | `f"{1234567:,.0f}"` | `"1,234,567"` |
| `{:.2%}` | `f"{0.1234:.2%}"` | `"12.34%"` |
| `{:+.2f}` | `f"{3.14:+.2f}"` | `"+3.14"` |
| `{:>10,.2f}` | `f"{1234.5:>10,.2f}"` | `"  1,234.50"` |

## Resources

- [Python f-string documentation](https://docs.python.org/3/reference/lexical_analysis.html#f-strings)
- [Format specification mini-language](https://docs.python.org/3/library/string.html#formatspec)
- [Unicode character list](https://unicode-table.com/)
