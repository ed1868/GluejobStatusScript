import boto3
import csv
from datetime import datetime

def get_logging_audit():
    glue = boto3.client('glue')
    paginator = glue.get_paginator('get_jobs')
    
    audit_data = []
    print("Scanning Glue jobs for Continuous Logging...")

    total_jobs_scanned = 0
    jobs_with_logging = 0
    
    for page in paginator.paginate():
        for job in page['Jobs']:
            total_jobs_scanned += 1
            job_name = job['Name']
            print(f"Checking job: {job_name}")
            # Get default arguments, handle if None
            default_args = job.get('DefaultArguments', {}) or {}
            
            # Check for the specific flag
            continuous_log_flag = default_args.get('--enable-continuous-cloudwatch-log')
            
            if continuous_log_flag == 'true':
                jobs_with_logging += 1
                print(f"  --> Continuous Logging is ENABLED for {job_name}")
                last_modified = job.get('LastModifiedOn', datetime.now()).strftime('%Y-%m-%d %H:%M:%S')
                worker_type = job.get('WorkerType', 'Unknown')
                
                audit_data.append({
                    'Job Name': job_name,
                    'Continuous Logging': 'ENABLED',
                    'Worker Type': worker_type,
                    'Last Modified': last_modified
                })
            else:
                print(f"  --> Continuous Logging is NOT enabled for {job_name}")    

    print(f"\nScanned {total_jobs_scanned} jobs. Found {jobs_with_logging} jobs with Continuous Logging enabled.\n")
    return audit_data

def export_to_csv(data, filename=None):
    if not data:
        print("No jobs found with Continuous Logging enabled. No CSV generated.")
        return

    date_str = datetime.now().strftime('%Y%m%d')
    if filename is None:
        filename = f"glue_logging_audit_{date_str}.csv"

    keys = data[0].keys()
    
    with open(filename, 'w', newline='') as output_file:
        dict_writer = csv.DictWriter(output_file, fieldnames=keys)
        dict_writer.writeheader()
        dict_writer.writerows(data)
        
    print(f"\n✅ Success. Found {len(data)} jobs. List exported to: {filename}")

if __name__ == "__main__":
    print("Starting AWS Glue Continuous Logging Audit Script...\n")
    # 1. Get the list
    jobs_list = get_logging_audit()
    
    # 2. Export to CSV
    export_to_csv(jobs_list)
    print("Script execution complete.")