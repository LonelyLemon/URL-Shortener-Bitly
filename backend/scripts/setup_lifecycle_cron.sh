

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

echo "Setting up subscription lifecycle cron jobs..."
echo "Project root: $PROJECT_ROOT"

# Create cron job that runs every hour
CRON_COMMAND="0 * * * * cd $PROJECT_ROOT && PYTHONPATH=. python scripts/subscription_lifecycle_job.py >> logs/cron.log 2>&1"

echo "Proposed cron job:"
echo "$CRON_COMMAND"
echo ""

read -p "Do you want to add this cron job? (y/n): " -n 1 -r
echo ""

if [[ $REPLY =~ ^[Yy]$ ]]; then
    # Add to crontab
    (crontab -l 2>/dev/null; echo "$CRON_COMMAND") | crontab -
    echo "Cron job added successfully!"
    echo ""
    echo "You can view current cron jobs with: crontab -l"
    echo "You can remove this job later with: crontab -e"
else
    echo "Cron job not added. You can add it manually later:"
    echo "Run: crontab -e"
    echo "Add: $CRON_COMMAND"
fi

echo ""
echo "Note: Make sure the following directories exist:"
echo "- $PROJECT_ROOT/logs/"
echo ""
echo "The job will:"
echo "- Run every hour at minute 0"
echo "- Process expired subscriptions"
echo "- Handle trial expirations"
echo "- Execute auto-renewals"
echo "- Apply scheduled plan changes"
echo "- Handle grace periods"
echo ""
echo "Logs will be written to:"
echo "- $PROJECT_ROOT/logs/subscription_lifecycle.log"
echo "- $PROJECT_ROOT/logs/cron.log"