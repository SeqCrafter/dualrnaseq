import java.nio.file.Files
import nextflow.util.MemoryUnit

class WorkflowSupport {
static boolean enabled(value) {
    value != null && value.toString().toBoolean()
}

static String nfcoreHeader(params, workflow) {
    // Log colors ANSI codes
    def c_black = WorkflowSupport.enabled(params.monochrome_logs) ? '' : "\033[0;30m";
    def c_blue = WorkflowSupport.enabled(params.monochrome_logs) ? '' : "\033[0;34m";
    def c_cyan = WorkflowSupport.enabled(params.monochrome_logs) ? '' : "\033[0;36m";
    def c_dim = WorkflowSupport.enabled(params.monochrome_logs) ? '' : "\033[2m";
    def c_green = WorkflowSupport.enabled(params.monochrome_logs) ? '' : "\033[0;32m";
    def c_purple = WorkflowSupport.enabled(params.monochrome_logs) ? '' : "\033[0;35m";
    def c_reset = WorkflowSupport.enabled(params.monochrome_logs) ? '' : "\033[0m";
    def c_white = WorkflowSupport.enabled(params.monochrome_logs) ? '' : "\033[0;37m";
    def c_yellow = WorkflowSupport.enabled(params.monochrome_logs) ? '' : "\033[0;33m";

    return """    -${c_dim}--------------------------------------------------${c_reset}-
                                            ${c_green},--.${c_black}/${c_green},-.${c_reset}
    ${c_blue}        ___     __   __   __   ___     ${c_green}/,-._.--~\'${c_reset}
    ${c_blue}  |\\ | |__  __ /  ` /  \\ |__) |__         ${c_yellow}}  {${c_reset}
    ${c_blue}  | \\| |       \\__, \\__/ |  \\ |___     ${c_green}\\`-._,-`-,${c_reset}
                                            ${c_green}`._,._,\'${c_reset}
    ${c_purple}  nf-core/dualrnaseq v${workflow.manifest.version}${c_reset}
    -${c_dim}--------------------------------------------------${c_reset}-
    """.stripIndent()
}


static void checkHostname(params, workflow, log) {
    def c_reset = WorkflowSupport.enabled(params.monochrome_logs) ? '' : "\033[0m"
    def c_white = WorkflowSupport.enabled(params.monochrome_logs) ? '' : "\033[0;37m"
    def c_red = WorkflowSupport.enabled(params.monochrome_logs) ? '' : "\033[1;91m"
    def c_yellow_bold = WorkflowSupport.enabled(params.monochrome_logs) ? '' : "\033[1;93m"
    if (params.hostnames) {
        def hostname = "hostname".execute().text.trim()
        params.hostnames.each { prof, hnames ->
            hnames.each { hname ->
                if (hostname.contains(hname) && !workflow.profile.contains(prof)) {
                    log.error "====================================================\n" +
                            "  ${c_red}WARNING!${c_reset} You are running with `-profile $workflow.profile`\n" +
                            "  but your machine hostname is ${c_white}'$hostname'${c_reset}\n" +
                            "  ${c_yellow_bold}It's highly recommended that you use `-profile $prof${c_reset}`\n" +
                            "============================================================"
                }
            }
        }
    }
}

static void onComplete(params, workflow, nextflow, log, completion, projectDir, reportDir) {

    // Set up the e-mail variables
    def subject = "[nf-core/dualrnaseq] Successful: $workflow.runName"
    if (!workflow.success) {
        subject = "[nf-core/dualrnaseq] FAILED: $workflow.runName"
    }
    def email_fields = [:]
    email_fields['version'] = workflow.manifest.version
    email_fields['runName'] = completion.runName ?: workflow.runName
    email_fields['success'] = workflow.success
    email_fields['dateComplete'] = workflow.complete
    email_fields['duration'] = workflow.duration
    email_fields['exitStatus'] = workflow.exitStatus
    email_fields['errorMessage'] = (workflow.errorMessage ?: 'None')
    email_fields['errorReport'] = (workflow.errorReport ?: 'None')
    email_fields['commandLine'] = workflow.commandLine
    email_fields['projectDir'] = workflow.projectDir
    email_fields['summary'] = completion.summary ?: [:]
    email_fields['summary']['Date Started'] = workflow.start
    email_fields['summary']['Date Completed'] = workflow.complete
    email_fields['summary']['Pipeline script file path'] = workflow.scriptFile
    email_fields['summary']['Pipeline script hash ID'] = workflow.scriptId
    if (workflow.repository) email_fields['summary']['Pipeline repository Git URL'] = workflow.repository
    if (workflow.commitId) email_fields['summary']['Pipeline repository Git Commit'] = workflow.commitId
    if (workflow.revision) email_fields['summary']['Pipeline Git branch/tag'] = workflow.revision
    email_fields['summary']['Nextflow Version'] = nextflow.version
    email_fields['summary']['Nextflow Build'] = nextflow.build
    email_fields['summary']['Nextflow Compile Timestamp'] = nextflow.timestamp

    // On success try attach the multiqc report
    def mqc_report = null
    try {
        if (workflow.success) {
            mqc_report = completion.multiqcReport
            if (mqc_report instanceof List) {
                log.warn "[nf-core/dualrnaseq] Found multiple reports from process 'multiqc', will use only one"
                mqc_report = mqc_report[0]
            }
        }
    } catch (all) {
        log.warn "[nf-core/dualrnaseq] Could not attach MultiQC report to summary email"
    }

    // Check if we are only sending emails on failure
    def email_address = params.email
    if (!params.email && params.email_on_fail && !workflow.success) {
        email_address = params.email_on_fail
    }

    // Render the TXT template
    def engine = new groovy.text.GStringTemplateEngine()
    def tf = new File("$projectDir/assets/email_template.txt")
    def txt_template = engine.createTemplate(tf).make(email_fields)
    def email_txt = txt_template.toString()

    // Render the HTML template
    def hf = new File("$projectDir/assets/email_template.html")
    def html_template = engine.createTemplate(hf).make(email_fields)
    def email_html = html_template.toString()

    def maxEmailSize = MemoryUnit.of(params.max_multiqc_email_size.toString()).toBytes()
    if (email_address) {
        try {
            def payload
            if (WorkflowSupport.enabled(params.plaintext_email)) {
                payload = "To: ${email_address}\nSubject: ${subject}\nMIME-Version: 1.0\nContent-Type: text/plain; charset=UTF-8\n\n${email_txt}"
            } else {
                def smail_fields = [email: email_address, subject: subject, email_txt: email_txt, email_html: email_html, projectDir: "$projectDir", mqcFile: mqc_report, mqcMaxSize: maxEmailSize]
                def sf = new File("$projectDir/assets/sendmail_template.txt")
                payload = engine.createTemplate(sf).make(smail_fields).toString()
            }
            def sendmail = ['sendmail', '-t'].execute()
            sendmail.outputStream.withWriter('UTF-8') { writer -> writer << payload }
            sendmail.waitForProcessOutput()
            if (sendmail.exitValue() != 0) throw new IOException('sendmail returned a non-zero status')
            log.info "[nf-core/dualrnaseq] Sent summary e-mail to $email_address (sendmail)"
        } catch (all) {
            // Portable fallback sends plain text without platform-specific attachment flags.
            try {
                def mail = ['mail', '-s', subject, email_address].execute()
                mail.outputStream.withWriter('UTF-8') { writer -> writer << email_txt }
                mail.waitForProcessOutput()
                if (mail.exitValue() != 0) throw new IOException('mail returned a non-zero status')
                log.info "[nf-core/dualrnaseq] Sent summary e-mail to $email_address (mail)"
            } catch (mailError) {
                log.warn "[nf-core/dualrnaseq] Unable to send summary e-mail: ${mailError.message}"
            }
        }
    }

    // Write summary e-mail HTML to a file
    try {
        Files.createDirectories(reportDir)
        Files.write(reportDir.resolve('pipeline_report.html'), email_html.getBytes('UTF-8'))
        Files.write(reportDir.resolve('pipeline_report.txt'), email_txt.getBytes('UTF-8'))
    } catch (reportError) {
        log.warn "[nf-core/dualrnaseq] Unable to write completion reports: ${reportError.message}"
    }

    def c_green = WorkflowSupport.enabled(params.monochrome_logs) ? '' : "\033[0;32m";
    def c_purple = WorkflowSupport.enabled(params.monochrome_logs) ? '' : "\033[0;35m";
    def c_red = WorkflowSupport.enabled(params.monochrome_logs) ? '' : "\033[0;31m";
    def c_reset = WorkflowSupport.enabled(params.monochrome_logs) ? '' : "\033[0m";

    if (workflow.stats.ignoredCount > 0 && workflow.success) {
        log.info "-${c_purple}Warning, pipeline completed, but with errored process(es) ${c_reset}-"
        log.info "-${c_red}Number of ignored errored process(es) : ${workflow.stats.ignoredCount} ${c_reset}-"
        log.info "-${c_green}Number of successfully ran process(es) : ${workflow.stats.succeedCount} ${c_reset}-"
    }

    if (workflow.success) {
        log.info "-${c_purple}[nf-core/dualrnaseq]${c_green} Pipeline completed successfully${c_reset}-"
    } else {
        checkHostname(params, workflow, log)
        log.info "-${c_purple}[nf-core/dualrnaseq]${c_red} Pipeline completed with errors${c_reset}-"
    }

}
}
