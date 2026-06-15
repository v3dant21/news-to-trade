#!/bin/bash
# trading_routine.sh - The Claude Code Scheduler
# This script acts as the infinite loop that replaces cron and orchestrates the autonomous agent.

# Configuration
WATCHLIST="AAPL, MSFT, GOOGL"
SLEEP_INTERVAL=14400 # 4 hours in seconds

echo "==================================================="
echo " Starting Autonomous Trading Routine "
echo " Watchlist: $WATCHLIST"
echo " Interval: Every 4 hours"
echo "==================================================="

while true; do
    echo ""
    echo "---------------------------------------------------"
    echo "[$(date)] Waking up Agent..."
    echo "---------------------------------------------------"
    
    # Trigger Claude Code with the orchestrator prompt
    # The agent will automatically utilize the Perplexity, Alpaca, and ClickUp skills
    claude -p "You are an autonomous trading agent. Follow these exact steps:
    1. Research: Use your Perplexity skill to gather the latest fundamental news and macro shifts from the last 4 hours for these tickers: $WATCHLIST.
    2. Analyze: Use your internal logic to synthesize the research against our trading strategy.
    3. Execute: If you identify a high-conviction catalyst, use your Alpaca skill to execute a market order. If no catalyst, do nothing.
    4. Log: Use your ClickUp skill to create a task in my Trading Log detailing your research summary, decision, and any executed order IDs.
    
    Execute this workflow autonomously and concisely."
    
    echo "---------------------------------------------------"
    echo "[$(date)] Routine iteration complete. Sleeping..."
    echo "---------------------------------------------------"
    sleep $SLEEP_INTERVAL
done
