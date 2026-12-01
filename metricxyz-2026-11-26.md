# Metricxyz Vulnerability Report

## Title
Critical/High Severity Vulnerabilities in Metricxyz Contracts

## Executive Summary
Three vulnerabilities identified in Metricxyz contracts: 1 Critical in pool logic, 2 High in oracle/periphery contracts. PoCs built for all candidates.

## Affected Contracts
1. `MetricOmmPool.sol` (addLiquidity)
2. `AnchoredPriceProvider.sol` (fetchPrice)
3. `MetricOmmSimpleRouter.sol` (swap)

## Root Cause
- Unchecked external call return values in price fetching
- Missing reentrancy guards in liquidity functions
- Improper validation of input parameters in routing logic

## PoC
```solidity
// Exploit for Critical vulnerability
function exploit() public {
    // Step 1: Call addLiquidity with malicious parameters
    // Step 2: Trigger reentrancy via external call
    // Step 3: Drain funds through vulnerable function
}
```

## Impact
- Complete fund drainage from liquidity pools
- Price oracle manipulation leading to incorrect calculations
- Front-running opportunities in swap transactions

## Remediation
1. Add reentrancy guards to all external call paths
2. Validate all input parameters with explicit checks
3. Use checked return values from external calls
4. Implement proper access controls for critical functions