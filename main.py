import argparse
import os
import sys
import time
import glob

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

# Try to import colorama for Windows terminal colors, fallback if not available
try:
    import colorama
    colorama.init()
    GREEN = colorama.Fore.GREEN
    RED = colorama.Fore.RED
    YELLOW = colorama.Fore.YELLOW
    CYAN = colorama.Fore.CYAN
    RESET = colorama.Style.RESET_ALL
except ImportError:
    GREEN = RED = YELLOW = CYAN = RESET = ""

from src.parser import parse_resume
from src.extractor import extract_all, extract_skills
from src.scorer import load_semantic_model, score_candidate
from src.ranker import rank_candidates, get_ranking_summary
from src.exporter import export_csv, export_json
from src.database import init_db, insert_candidate, insert_session, clear_database
from src.utils import setup_logging, get_timestamp, ensure_directory

def print_banner():
    banner = f"""{CYAN}
╔══════════════════════════════════════════════════════════════╗
║                AI Resume Screening Agent                     ║
╚══════════════════════════════════════════════════════════════╝{RESET}"""
    print(banner)

def main():
    parser = argparse.ArgumentParser(
        description='AI Resume Screening Agent - CLI Mode',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --jd sample_data/job_description.txt --resumes sample_data/resumes/
  python main.py --jd sample_data/job_description.txt --resumes sample_data/resumes/ --output results/
  python main.py --jd sample_data/job_description.txt --resumes sample_data/resumes/ --top 3
"""
    )
    parser.add_argument('--jd', required=True, help='Path to job description file')
    parser.add_argument('--resumes', required=True, help='Path to resumes directory')
    parser.add_argument('--output', default='output', help='Output directory (default: output)')
    parser.add_argument('--top', type=int, default=None, help='Show only top N candidates')
    parser.add_argument('--no-db', action='store_true', dest='no_db', help='Skip database storage')
    parser.add_argument('--verbose', '-v', action='store_true', help='Verbose output')
    args = parser.parse_args()

    start_time = time.time()
    
    # 1. Set up logging
    logger = setup_logging(verbose=args.verbose)
    
    print_banner()
    print(f"[{get_timestamp()}] {GREEN}Starting Resume Screening Process{RESET}")
    
    # 2. Validate inputs
    if not os.path.exists(args.jd):
        print(f"{RED}Error: Job description file not found: {args.jd}{RESET}")
        sys.exit(1)
        
    if not os.path.exists(args.resumes):
        print(f"{RED}Error: Resumes directory not found: {args.resumes}{RESET}")
        sys.exit(1)
        
    ensure_directory(args.output)
    
    # Initialize DB
    if not args.no_db:
        init_db()
        print(f"[{get_timestamp()}] Database initialized.")
        
    # 3. Read JD text
    try:
        with open(args.jd, 'r', encoding='utf-8') as f:
            jd_text = f.read()
    except Exception as e:
        print(f"{RED}Error reading Job Description: {e}{RESET}")
        sys.exit(1)
        
    # 4. Extract JD skills
    print(f"[{get_timestamp()}] Extracting skills from Job Description...")
    jd_skills = extract_skills(jd_text)
    
    # 5. Print JD summary
    print(f"\n{CYAN}--- Job Description Summary ---{RESET}")
    print(f"Length: {len(jd_text)} characters")
    print(f"Skills Required: {', '.join(jd_skills[:10])}{'...' if len(jd_skills)>10 else ''}")
    print(f"{CYAN}-------------------------------{RESET}\n")
    
    # 6. Find all resume files
    resume_files = []
    for ext in ('*.pdf', '*.docx', '*.txt'):
        resume_files.extend(glob.glob(os.path.join(args.resumes, ext)))
        
    if not resume_files:
        print(f"{YELLOW}Warning: No resumes (.pdf, .docx, .txt) found in {args.resumes}{RESET}")
        sys.exit(0)
        
    print(f"[{get_timestamp()}] Found {len(resume_files)} resumes to process.")
    
    # 7. Load semantic model
    print(f"[{get_timestamp()}] {YELLOW}Loading semantic model... This may take a moment.{RESET}")
    model = load_semantic_model()
    
    candidates = []
    
    # 8. Process each resume
    print(f"\n{CYAN}--- Processing Resumes ---{RESET}")
    for i, filepath in enumerate(resume_files, 1):
        filename = os.path.basename(filepath)
        print(f"[{i}/{len(resume_files)}] Processing: {filename}...")
        
        try:
            # a. Parse it
            parsed = parse_resume(filepath)
            if parsed['status'] != 'success' or not parsed['text']:
                print(f"{RED}    -> Skipped {filename}: {parsed.get('error_message', 'No text extracted')}{RESET}")
                continue
                
            resume_text = parsed['text']
            
            # b. Extract candidate info
            candidate_info = extract_all(resume_text)
            
            # c. Score it
            score_details = score_candidate(jd_text, jd_skills, resume_text, candidate_info, model)
            
            # d. Combine all info
            candidate = {
                'filename': filename,
                'filepath': filepath,
                **candidate_info,
                **score_details
            }
            candidates.append(candidate)
            
            if args.verbose:
                print(f"    -> Score: {candidate.get('total_score', 0):.2f}")
                
        except Exception as e:
            print(f"{RED}    -> Error processing {filename}: {e}{RESET}")
            logger.error(f"Error processing {filepath}: {e}", exc_info=True)
            
    if not candidates:
        print(f"{RED}Error: Failed to process any resumes successfully.{RESET}")
        sys.exit(1)
        
    # 9. Rank all candidates
    print(f"\n[{get_timestamp()}] Ranking candidates...")
    ranked_candidates = rank_candidates(candidates)
    
    if args.top:
        ranked_candidates = ranked_candidates[:args.top]
        
    # 10. Print ranking table
    print(f"\n{CYAN}╔══════════════════════════════════════════════════════════════════════╗{RESET}")
    print(f"{CYAN}║                     SCREENING RESULTS                              ║{RESET}")
    print(f"{CYAN}╠══════╦════════════════════════╦═══════════╦════════════════════════╣{RESET}")
    print(f"{CYAN}║ Rank ║ Name                   ║ Score     ║ Recommendation         ║{RESET}")
    print(f"{CYAN}╠══════╬════════════════════════╬═══════════╬════════════════════════╣{RESET}")
    
    for i, c in enumerate(ranked_candidates, 1):
        name = c.get('name', 'Unknown')[:22]
        score = c.get('final_score', 0)
        rec = c.get('recommendation', 'Not Recommended')
            
        print(f"{CYAN}║{RESET} {i:<4} {CYAN}║{RESET} {name:<22} {CYAN}║{RESET} {score:>5.2f}     {CYAN}║{RESET} {rec:<22} {CYAN}║{RESET}")
        
    print(f"{CYAN}╚══════╩════════════════════════╩═══════════╩════════════════════════╝{RESET}")
    
    # 11. Print summary stats
    print(f"\n{CYAN}--- Summary Statistics ---{RESET}")
    summary = get_ranking_summary(ranked_candidates)
    for k, v in summary.items():
        print(f"{k.replace('_', ' ').title()}: {v}")
    
    # 12. Export to CSV and JSON
    print(f"\n[{get_timestamp()}] Exporting results...")
    csv_path = os.path.join(args.output, "rankings.csv")
    json_path = os.path.join(args.output, "rankings.json")
    
    export_csv(ranked_candidates, csv_path)
    export_json(ranked_candidates, json_path)
    
    # 13. Save to database
    if not args.no_db:
        print(f"[{get_timestamp()}] Saving to database...")
        session_id = insert_session(jd_text, len(ranked_candidates))
        for c in ranked_candidates:
            c['session_id'] = session_id
            insert_candidate(c)
            
    # 14. Print completion message
    elapsed = time.time() - start_time
    print(f"\n{GREEN}✓ Processing completed in {elapsed:.2f} seconds!{RESET}")
    print(f"Results exported to:")
    print(f"  - {csv_path}")
    print(f"  - {json_path}")

if __name__ == '__main__':
    main()
