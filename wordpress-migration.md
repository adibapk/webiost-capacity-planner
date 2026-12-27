# Storage worksheet for a WordPress migration

A site that fits on the new host today may run out of room as soon as you copy it to staging. This worksheet separates the web files, the database, optional preview copies and mail. It works offline with the Python standard library.

## Measure each installation once

In WordPress, open **Tools → Site Health → Info → Directories and Sizes**. If you use the combined installation total, subtract the database size to get the files column. Do not add uploads or plugins a second time. Alternatively use separate file and database totals from the source host. Use GB throughout. A gigabyte is 1,000 MB in this worksheet.

Create a local CSV using the following fictional example. Use simple labels instead of customer names. Count mail once per mailbox, even when multiple domains forward to the same place. For multisite, measure the shared installation once and confirm how the provider counts subsites separately.

```csv
site,files_gb,database_gb,mail_gb,staging
shop,5,1,2,yes
blog,3.5,0.5,0,no
```

From the project folder, try the included file with Python 3.9 or later.

```sh
python migration.py migration-example.csv --growth 20
```

## Check the arithmetic

| Item | Calculation | GB |
| --- | --- | ---: |
| Two live sites | 5 + 1 + 3.5 + 0.5 | 10 |
| Private preview of the shop | 5 + 1 | 6 |
| Website budget | 16 × 1.20, rounded up | 20 |
| Mail, measured separately | 2 + 0 | 2 |

Without the preview, the web budget falls to 12 GB. If mail shares the same allowance, reserve at least another 2 GB in this example, plus any mail growth. Backups, temporary exports, logs and provider overhead can also require space. Some hosts allocate staging separately. Confirm their policy before treating 20 GB as a purchasing limit.

For a worked plan comparison, enter two sites and 20 GB into [Webiost’s WordPress plan finder](https://webiost.com/hosting/managed-wordpress-hosting#wordpress-plan-finder). If you are comparing an all-in-one account, use the [cPanel storage checks](https://webiost.com/hosting/shared-hosting#cpanel-move) to check how mail affects the same limit.

## Decide whether to switch

A storage estimate cannot establish that your copy works. Check the latest order number and inspect one recent upload on the preview. If live orders have continued, agree a final sync before switching. Use the [WordPress move and rollback checklist](https://webiost.com/migrate-hosting/#wordpress-move) to record the handover. See also the [official WordPress migration guide](https://developer.wordpress.org/advanced-administration/upgrade/migrating/).

## Rehearse a rollback before changing DNS

Suppose a shop preview contains order 218 but the live shop now shows order 221. Freeze the cutover, not the live checkout. Confirm the latest payment and order records with the shop owner. Have the migration operator include the missing changes in the final sync. Order numbers alone cannot prove three sales because sequences can have gaps.

Record the source database, mail provider, DNS owner and rollback contact in the [migration inventory](https://webiost.com/migrate-hosting/#migration-inventory). Keep the source intact until the owner verifies a recent order, an upload and the agreed mail route. If the new site has already accepted writes, reconcile those changes before switching back. A DNS reversal alone can leave two different order histories.

Published by Webiost. The linked plan and migration examples are our own. The script does not contact a hosting provider, change DNS or place orders.
