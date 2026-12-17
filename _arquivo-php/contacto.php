<?php
/**
 * Abracaixilhos — processamento seguro do pedido de orçamento.
 *
 * Proteções: CSRF (token de sessão), verificação de origem, honeypot,
 * tempo mínimo de preenchimento, limite de envios por IP, validação e
 * limpeza de todos os campos, anti header-injection, validação real do
 * tipo de imagem (finfo + getimagesize) e respostas JSON sem detalhes internos.
 */
declare(strict_types=1);

$config = require __DIR__ . '/config.php';

/* ---------- Cabeçalhos de segurança ---------- */
header('Content-Type: application/json; charset=utf-8');
header('X-Content-Type-Options: nosniff');
header('Cache-Control: no-store');
header('Referrer-Policy: same-origin');

function respond(int $code, array $data): void
{
    http_response_code($code);
    echo json_encode($data, JSON_UNESCAPED_UNICODE);
    exit;
}

/* ---------- Sessão com cookie seguro ---------- */
$https = (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off')
    || (($_SERVER['HTTP_X_FORWARDED_PROTO'] ?? '') === 'https');
session_name('abx_session');
session_set_cookie_params([
    'lifetime' => 0,
    'path'     => '/',
    'secure'   => $https,
    'httponly' => true,
    'samesite' => 'Strict',
]);
ini_set('session.use_strict_mode', '1');
ini_set('session.use_only_cookies', '1');
session_start();

/* ---------- GET ?action=token → emite token CSRF ---------- */
if ($_SERVER['REQUEST_METHOD'] === 'GET') {
    if (($_GET['action'] ?? '') !== 'token') {
        respond(404, ['ok' => false]);
    }
    if (empty($_SESSION['csrf'])) {
        $_SESSION['csrf'] = bin2hex(random_bytes(32));
    }
    $_SESSION['csrf_time'] = time();
    respond(200, ['token' => $_SESSION['csrf']]);
}

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    header('Allow: GET, POST');
    respond(405, ['ok' => false, 'message' => 'Método não permitido.']);
}

$fail = static function (string $msg = 'Não foi possível validar o pedido. Atualize a página e tente novamente.', int $code = 400): void {
    respond($code, ['ok' => false, 'message' => $msg]);
};

/* ---------- Origem (mesmo domínio) ---------- */
$host = strtolower((string)($_SERVER['HTTP_HOST'] ?? ''));
$origin = (string)($_SERVER['HTTP_ORIGIN'] ?? ($_SERVER['HTTP_REFERER'] ?? ''));
if ($origin !== '') {
    $oHost = strtolower((string)parse_url($origin, PHP_URL_HOST));
    $oPort = parse_url($origin, PHP_URL_PORT);
    if ($oPort) { $oHost .= ':' . $oPort; }
    if ($oHost !== $host) {
        $fail('Origem do pedido inválida.', 403);
    }
}

/* ---------- CSRF ---------- */
$token = (string)($_POST['_token'] ?? '');
if (empty($_SESSION['csrf']) || !hash_equals($_SESSION['csrf'], $token)) {
    $fail();
}

/* ---------- Honeypot + tempo mínimo (bots) ---------- */
if (!empty($_POST['website'])) {
    respond(200, ['ok' => true]); // finge sucesso para não dar pistas
}
if (time() - (int)($_SESSION['csrf_time'] ?? 0) < (int)$config['min_seconds']) {
    $fail('Envio demasiado rápido. Aguarde uns segundos e tente de novo.', 429);
}

/* ---------- Limite de envios por IP ---------- */
$ip = (string)($_SERVER['REMOTE_ADDR'] ?? '0.0.0.0');
$rlDir = rtrim($config['storage_dir'], '/');
if (!is_dir($rlDir)) {
    @mkdir($rlDir, 0700, true);
}
$rlFile = $rlDir . '/rl_' . hash('sha256', $ip . $config['secret_salt']) . '.json';
$now = time();
$hits = [];
if (is_file($rlFile)) {
    $hits = json_decode((string)file_get_contents($rlFile), true) ?: [];
}
$hits = array_values(array_filter($hits, static fn($t) => is_int($t) && $t > $now - 3600));
if (count($hits) >= (int)$config['max_per_hour']) {
    $fail('Atingiu o limite de pedidos. Tente mais tarde ou ligue-nos.', 429);
}

/* ---------- Validação ---------- */
function clean(string $key, int $max): string
{
    $v = (string)($_POST[$key] ?? '');
    $v = str_replace("\0", '', $v);
    $v = preg_replace('/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]/u', '', $v) ?? '';
    $v = trim($v);
    return mb_substr($v, 0, $max, 'UTF-8');
}
function oneLine(string $v): string
{
    return trim(preg_replace('/[\r\n\t]+/', ' ', $v) ?? '');
}

$services = [
    'janelas-aluminio' => 'Janelas em Alumínio', 'pvc' => 'Caixilharia em PVC',
    'portas-entrada' => 'Portas de Entrada', 'claraboias' => 'Clarabóias',
    'estores' => 'Estores', 'portadas' => 'Portadas', 'guardas-vidro' => 'Guardas de Vidro',
    'marquises' => 'Marquises', 'telheiros' => 'Telheiros',
    'outro' => 'Outro trabalho',
];
$prazos = ['urgente' => 'O mais rápido possível', '1-3meses' => '1 a 3 meses', '3+meses' => 'Mais de 3 meses', 'a-avaliar' => 'Ainda a avaliar'];
$prefs = ['email' => 'Email', 'telefone' => 'Telefone', 'whatsapp' => 'WhatsApp'];

// Um ou mais serviços (checkboxes servico[])
$rawServ = $_POST['servico'] ?? [];
if (!is_array($rawServ)) { $rawServ = [$rawServ]; }
$servList = [];
foreach (array_slice($rawServ, 0, 20) as $sv) {
    $sv = is_string($sv) ? substr(trim($sv), 0, 40) : '';
    if (isset($services[$sv]) && !in_array($sv, $servList, true)) { $servList[] = $sv; }
}
$localidade = oneLine(clean('localidade', 80));
$prazo      = clean('prazo', 20);
$mensagem   = clean('mensagem', 3000);
$nome       = oneLine(clean('nome', 80));
$email      = oneLine(clean('email', 120));
$telefone   = oneLine(clean('telefone', 20));
$pref       = clean('preferencia', 20);
$rgpd       = ($_POST['rgpd'] ?? '') === '1';

$errors = [];
if (count($servList) < 1) { $errors[] = 'serviço'; }
if ($localidade === '')                     { $errors[] = 'localidade'; }
if (!isset($prazos[$prazo]))                { $prazo = 'a-avaliar'; }
if (mb_strlen($mensagem) < 5)               { $errors[] = 'descrição'; }
if (mb_strlen($nome) < 2)                   { $errors[] = 'nome'; }
if (!filter_var($email, FILTER_VALIDATE_EMAIL)) { $errors[] = 'email'; }
if (!preg_match('/^[+()\d\s-]{9,20}$/', $telefone)) { $errors[] = 'telefone'; }
if (!isset($prefs[$pref]))                  { $pref = 'email'; }
if (!$rgpd)                                 { $errors[] = 'consentimento RGPD'; }
if ($errors) {
    $fail('Verifique os campos: ' . implode(', ', $errors) . '.', 422);
}
// Anti-spam simples: demasiados links na mensagem
if (preg_match_all('~https?://~i', $mensagem) > 2) {
    $fail('A mensagem contém demasiados links.', 422);
}

/* ---------- Fotografia (opcional) ---------- */
$attachment = null;
if (!empty($_FILES['foto']) && ($_FILES['foto']['error'] ?? UPLOAD_ERR_NO_FILE) !== UPLOAD_ERR_NO_FILE) {
    $f = $_FILES['foto'];
    if ($f['error'] !== UPLOAD_ERR_OK || !is_uploaded_file($f['tmp_name'])) {
        $fail('Não foi possível receber a fotografia.', 422);
    }
    if ($f['size'] > 5 * 1024 * 1024) {
        $fail('A fotografia excede 5 MB.', 422);
    }
    $allowed = ['image/jpeg' => 'jpg', 'image/png' => 'png', 'image/webp' => 'webp'];
    $mime = (new finfo(FILEINFO_MIME_TYPE))->file($f['tmp_name']);
    $info = @getimagesize($f['tmp_name']);
    if (!isset($allowed[$mime]) || $info === false || ($info['mime'] ?? '') !== $mime) {
        $fail('Formato de imagem inválido (use JPG, PNG ou WEBP).', 422);
    }
    // Nome de ficheiro gerado por nós — nunca o nome original
    $attachment = [
        'name' => 'foto-' . date('Ymd-His') . '.' . $allowed[$mime],
        'mime' => $mime,
        'data' => (string)file_get_contents($f['tmp_name']),
    ];
}

/* ---------- Construção do email ---------- */
$servNames = implode(' + ', array_map(static fn($k) => $services[$k], $servList));
$h = static fn(string $s): string => htmlspecialchars($s, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
$rows = [
    (count($servList) > 1 ? 'Serviços' : 'Serviço') => $servNames, 'Localidade' => $localidade, 'Prazo' => $prazos[$prazo],
    'Nome' => $nome, 'Email' => $email, 'Telefone' => $telefone, 'Prefere contacto por' => $prefs[$pref],
];
$text = "Novo pedido de orçamento pelo site\n\n";
$html = '<h2 style="font-family:Arial,sans-serif;color:#015CAD">Novo pedido de orçamento</h2><table style="font-family:Arial,sans-serif;font-size:14px;border-collapse:collapse">';
foreach ($rows as $k => $v) {
    $text .= "$k: $v\n";
    $html .= '<tr><td style="padding:6px 14px 6px 0;font-weight:bold;color:#333">' . $h($k) . '</td><td style="padding:6px 0">' . $h($v) . '</td></tr>';
}
$text .= "\nDescrição:\n$mensagem\n";
$html .= '</table><h3 style="font-family:Arial,sans-serif;color:#333">Descrição</h3><p style="font-family:Arial,sans-serif;font-size:14px;white-space:pre-wrap">' . nl2br($h($mensagem)) . '</p>';
$html .= '<p style="font-family:Arial,sans-serif;font-size:12px;color:#888">Enviado em ' . date('d/m/Y H:i') . '</p>';

$subjectRaw = 'Pedido de orçamento: ' . $servNames . ' — ' . $nome;
$subject = '=?UTF-8?B?' . base64_encode(oneLine($subjectRaw)) . '?=';
$fromName = '=?UTF-8?B?' . base64_encode('Site Abracaixilhos') . '?=';

$boundaryMixed = 'mx_' . bin2hex(random_bytes(12));
$boundaryAlt   = 'al_' . bin2hex(random_bytes(12));
$headers = [
    'MIME-Version: 1.0',
    'From: ' . $fromName . ' <' . $config['mail_from'] . '>',
    'Reply-To: ' . $email, // já validado por FILTER_VALIDATE_EMAIL (sem CR/LF)
    'X-Mailer: Abracaixilhos-Site',
    'Content-Type: multipart/mixed; boundary="' . $boundaryMixed . '"',
];
$body  = "--$boundaryMixed\r\n";
$body .= "Content-Type: multipart/alternative; boundary=\"$boundaryAlt\"\r\n\r\n";
$body .= "--$boundaryAlt\r\nContent-Type: text/plain; charset=UTF-8\r\nContent-Transfer-Encoding: base64\r\n\r\n" . chunk_split(base64_encode($text)) . "\r\n";
$body .= "--$boundaryAlt\r\nContent-Type: text/html; charset=UTF-8\r\nContent-Transfer-Encoding: base64\r\n\r\n" . chunk_split(base64_encode($html)) . "\r\n";
$body .= "--$boundaryAlt--\r\n";
if ($attachment) {
    $body .= "--$boundaryMixed\r\n";
    $body .= 'Content-Type: ' . $attachment['mime'] . '; name="' . $attachment['name'] . "\"\r\n";
    $body .= "Content-Transfer-Encoding: base64\r\n";
    $body .= 'Content-Disposition: attachment; filename="' . $attachment['name'] . "\"\r\n\r\n";
    $body .= chunk_split(base64_encode($attachment['data'])) . "\r\n";
}
$body .= "--$boundaryMixed--\r\n";

$sent = @mail($config['mail_to'], $subject, $body, implode("\r\n", $headers), '-f' . $config['mail_from']);

if (!$sent) {
    error_log('[abracaixilhos] Falha no envio de email do formulário.');
    $fail('De momento não conseguimos enviar o pedido. Ligue-nos para ' . $config['phone'] . '.', 500);
}

/* ---------- Registar envio e renovar token ---------- */
$hits[] = $now;
@file_put_contents($rlFile, json_encode($hits), LOCK_EX);
$_SESSION['csrf'] = bin2hex(random_bytes(32));
session_regenerate_id(true);

respond(200, ['ok' => true]);
