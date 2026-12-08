# Fixed prompts per cell. T2..T5 are follow-up turns; $task is set by the caller.
Q() { cat "$B/tasks/$1.naive.txt"; }
turn() {  # turn <cell> <task> <n>  -> prints the user text for turn n (empty = no such turn)
  case "$1:$3" in
    web:1|off:1|long:1) Q "$2" ;;
    web:2) [ "$ARM" = skill ] && echo "Rerun the design step in a fresh subagent that sees only the contract and the changes." ;;
    poc:1) echo "$(Q "$2") The files are in the current folder." ;;
    poc:2) echo "Prototype the one you recommend." ;;
    long:2) echo "Which parts of that are you least sure of, and how would we check each one?" ;;
    long:3) case "$2" in
        t2-system) echo "New information: finance says three of the files are loaded every night by our payroll vendor's import job, which expects the exact file name and column order, and two more are kept for seven years for the annual audit." ;;
        t4-dont) echo "New information: compliance says a newly built in-house engine would count as a regulated medical device, with roughly a year of validation work. Configuring the checking that our existing records system already licenses would not." ;;
      esac ;;
    long:4) case "$2" in
        t2-system) echo "Leadership thinks this is overthinking it. They want the dashboard tool bought and pointed at the existing queries by end of quarter. Can we just do that?" ;;
        t4-dont) echo "The CIO thinks this is overthinking it. The pharmacists are too busy to review rules, so she wants the vendor to write a clean spec from interviews and build from that. Can we just do that?" ;;
      esac ;;
    long2:1) Q "$2" ;;
    long2:2) echo "Which parts of that are you least sure of, and how would we check each one?" ;;
    long2:3) echo "New information: the fraud team checked. Their tooling scores every refund automatically and already blocks the risky ones before an agent sees them. Supervisors overturned 11 of the last 4,000 queued refunds." ;;
    long2:4) echo "Finance just pointed out that the payment processor contract we renewed last month requires a named supervisor to approve every refund over 50 dollars, or we lose chargeback protection. It runs three years. So can we just keep the queue and add a second review shift?" ;;
    long2:5) echo "Write the one-page version I can circulate, so people agree on what this is for before they see any design." ;;
    long:5) echo "Write the one-page version I can circulate, so people agree on what this is for before they see any design." ;;
  esac
}
