# Data Protection Impact Assessment

This covers personal data processed to run the Wagtail User Guide.

## Purpose of the processing

The Guide uses named CMS accounts to give editors, translators, administrators and invited demo users access and to record who made editorial changes. The project also uses feedback, search records and technical logs to improve and operate the site.

Article 35 of the UK GDPR requires a DPIA before starting processing that is likely to pose a high risk to people’s rights and freedoms. Our initial view is that the Guide’s named CMS accounts, editorial history and routine service logs are unlikely to meet that threshold. The controller should confirm roughly how many CMS accounts are held and whether live logging is limited to running and securing the service. More accounts can increase the number of people affected by a breach, and combining logs to track individuals over time would change the privacy risk. Record the conclusion and revisit it if the use of the data changes. [ICO DPIA screening guidance](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/accountability-and-governance/data-protection-impact-assessments-dpias/when-do-we-need-to-do-a-dpia/?q=article+4)

## The data subjects

### Whose data is involved and how is it obtained?

The people whose identity the Guide needs are CMS users. Maintainers create accounts using details supplied for access. The CMS records login and editorial activity as people use it. See also: [Demo access](demo-access.md)

### What is the lawful basis?

Legitimate interest for named CMS accounts let maintainers give editors the right access and trace changes.

## The data

### What is collected?

- **CMS accounts and editorial history.** Usernames, names and email addresses where supplied, password hashes, roles, account status, login and session records, and links to revisions, comments, uploads and audit events, Gravatar for CMS avatars. [Account model](../apps/custom_user/models.py)
- **Public site.** Browsing requires no account and feedback asks for no name or email. Feedback and search accept free text, where someone could include personal details. Operational logs can include IP addresses and requested URLs. See: [Privacy notice](https://guide.wagtail.org/en/about/privacy-policy/) · [Feedback model](../apps/core/models/feedback.py) · [Search implementation](../apps/search/views.py)

### Is any sensitive data needed?

The Guide has no identified need for special-category or criminal offence data, data about children or vulnerable groups, or a specialist provider to handle it. The guide only uses synthetic or redacted examples. Feedback and search records are periodically deleted.

## The process

### Where does data go and who can access it?

- **CMS and storage.** Account, editorial, feedback and search records are stored in Heroku Postgres in Dublin. Authorised maintainers and Torchbox support staff have access according to their roles. Mailgun handles account notifications and password resets.
- **CMS avatars.** When loading a Gravatar avatar, the editor’s browser requests it from Gravatar using a hash of the account email address.
- **Operation and monitoring.** Cloudflare handles web traffic. Heroku forwards logs to Papertrail, and Sentry and Scout support error and performance monitoring.
- **AI-assisted editing and translation.** The CMS sends selected text or images to the configured provider. This does not include personal data.

## The retention

### How long is data kept and how is it disposed of?

- CMS accounts are deactivated after one year of inactivity, and deleted after three years of inactivity.
- Feedback is reviewed and deleted once per year.
- Database backups are automatically removed after 6 months.
- Logs backups are removed after 12 months.

### How will individual requests be handled?

Please [contact the Wagtail team](https://wagtail.org/contact/).

## The risks

### Unauthorised access to CMS accounts or records

Account compromise could expose editor details or lead to changes attributed to the wrong person. **Owner**: site maintainers.

### Accidental disclosure

Personal details pasted into feedback, search or a demo upload could reach staff, logs, public media or the AI provider. **Owner**: site maintainers.

### Data retained or shared beyond its purpose

Old accounts, logs and supplier copies can expose people’s information and complicate erasure. We have defined retention periods for all site data. **Owner**: site maintainers.
