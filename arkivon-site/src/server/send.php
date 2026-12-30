<?php
// Contact form. The settings below are filled in from site.config.mjs when the site is built.
declare(strict_types=1);

const FORM_TO   = '%%FORM_TO%%';
const FORM_COPY = '%%FORM_COPY%%';
const FORM_FROM = '%%FORM_FROM%%';
const BRAND     = '%%BRAND%%';
const DOMAIN    = '%%DOMAIN%%';
const SERVICES  = [%%SERVICES%%];

header('Cache-Control: no-store');
header('X-Robots-Tag: noindex');

function go(string $path): never {
    header('Location: ' . $path, true, 303);
    exit;
}

function field(string $name, int $max): string {
    $v = $_POST[$name] ?? '';
    if (!is_string($v)) { return ''; }
    $v = str_replace(["\r\n", "\r"], "\n", trim($v));
    // Remove control characters, but keep new lines and tabs.
    $v = preg_replace('/[^\P{C}\n\t]/u', '', $v) ?? '';
    return mb_substr($v, 0, $max);
}

function line(string $name, int $max): string {
    return trim(preg_replace('/\s+/u', ' ', field($name, $max)) ?? '');
}

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') { go('/contact/'); }

// Only accept the form from this website.
$origin = $_SERVER['HTTP_ORIGIN'] ?? '';
if ($origin !== '' && $origin !== 'null') {
    $host = strtolower((string) parse_url($origin, PHP_URL_HOST));
    $here = strtolower((string) preg_replace('/:\d+$/', '', $_SERVER['HTTP_HOST'] ?? ''));
    if ($host !== $here) { go('/contact/?problem=send#quote'); }
}

// Hidden field. People never see it, so only robots fill it in.
if (line('website', 200) !== '') { go('/thank-you/'); }

$name     = line('name', 100);
$email    = line('email', 200);
$postcode = strtoupper(line('postcode', 10));
$service  = line('service', 60);
$message  = field('message', 4000);

if (!in_array($service, SERVICES, true)) { $service = 'Not sure yet'; }
if ($name === '' || $postcode === '' || mb_strlen($message) < 10 || !filter_var($email, FILTER_VALIDATE_EMAIL)) {
    go('/contact/?problem=fields#quote');
}

// No more than 5 enquiries an hour from one connection.
$log = sys_get_temp_dir() . '/enq-' . hash('sha256', DOMAIN . ($_SERVER['REMOTE_ADDR'] ?? ''));
$now = time();
$sent = array_filter(array_map('intval', @file($log, FILE_IGNORE_NEW_LINES) ?: []), fn ($t) => $t > $now - 3600);
if (count($sent) >= 5) { go('/contact/?problem=many#quote'); }

$body = "Name: $name\n"
      . "Email: $email\n"
      . "Postcode: $postcode\n"
      . "Service: $service\n\n"
      . $message . "\n";

$headers = [
    'From' => mb_encode_mimeheader(BRAND . ' website', 'UTF-8') . ' <' . FORM_FROM . '>',
    'Reply-To' => $email,
    'MIME-Version' => '1.0',
    'Content-Type' => 'text/plain; charset=UTF-8',
    'Content-Transfer-Encoding' => '8bit',
];
$subject = mb_encode_mimeheader("Enquiry: $service, $postcode, $name", 'UTF-8');

// Two separate emails, so a problem with one inbox does not lose the enquiry.
$sentTo = 0;
foreach (array_filter([FORM_TO, FORM_COPY]) as $to) {
    if (@mail($to, $subject, $body, $headers, '-f' . FORM_FROM)) { $sentTo++; }
}
if ($sentTo === 0) {
    go('/contact/?problem=send#quote');
}
@file_put_contents($log, implode("\n", [...$sent, $now]), LOCK_EX);
go('/thank-you/');
