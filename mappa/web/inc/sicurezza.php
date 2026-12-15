<?php
/**
 * Le regole del sito che valgono con qualunque server (php -S di mappa/servi.sh, Apache): l'intestazione Host ammessa
 * (difesa dal DNS rebinding) e le intestazioni di sicurezza (CSP, nosniff, Referrer-Policy, niente X-Powered-By).
 * Con Apache il .htaccess manda le stesse intestazioni (Header always set le sostituisce: valgono quelle, identiche);
 * da qui arrivano anche dove i .htaccess non valgono (php -S) o mod_headers manca.
 *
 * L'Host ammesso. Con php -S (il server di servi.sh, in ascolto su 127.0.0.1) solo localhost, 127.0.0.1 e [::1], con
 * qualunque porta: una pagina web ostile che fa puntare un suo nome a 127.0.0.1 (DNS rebinding) manda il SUO nome
 * nell'Host e riceve 421. Altri nomi si aggiungono con la variabile d'ambiente U6_HOST (nomi separati da virgole, senza
 * porta; «*» ammette tutto): per esempio U6_HOST=mappa.casa mappa/servi.sh. Con Apache il controllo vale solo se
 * U6_HOST c'e' (SetEnv U6_HOST mappa.example.org nel .htaccess.locale o nel vhost): li' e' Apache a scegliere il sito
 * dal nome, e la Basic Auth con HTTPS lega gia' le credenziali all'origine.
 */
declare(strict_types=1);

// una volta sola anche se lo includono sia l'instradatore di php -S sia la pagina (lo stato dell'instradatore resta
// visibile allo script che serve), magari da due copie diverse del sito
if (!function_exists('u6_controlla_host')) {
    // le stesse del .htaccess: le pagine (fogli e script solo dal sito, stili in linea per le variabili delle immagini)
    define('U6_CSP_PAGINE', "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self'; "
        . "connect-src 'self'; frame-ancestors 'none'");
    // le risposte di api.php (JSON, PNG, CSV): niente da caricare
    define('U6_CSP_API', "default-src 'none'; img-src 'self'; frame-ancestors 'none'");

    /** I nomi aggiunti con U6_HOST (minuscoli, senza porta), o ['*'] per tutti; vuoto se non c'e'. */
    function u6_host_aggiunti(): array
    {
        $v = getenv('U6_HOST');
        if (!is_string($v) || $v === '') {
            $v = is_string($_SERVER['U6_HOST'] ?? null) ? $_SERVER['U6_HOST'] : '';
        }
        return array_values(array_filter(array_map(fn(string $h): string => strtolower(trim($h)), explode(',', $v)),
            fn(string $h): bool => $h !== ''));
    }

    /** L'Host della richiesta e' ammesso? (localhost, 127.0.0.1, [::1] con o senza porta, piu' i nomi di U6_HOST) */
    function u6_host_ammesso(?string $host = null): bool
    {
        $host = strtolower($host ?? (is_string($_SERVER['HTTP_HOST'] ?? null) ? $_SERVER['HTTP_HOST'] : ''));
        if (!preg_match('/^([a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)*|\[[0-9a-f:.]+\])(:[0-9]{1,5})?$/D', $host, $m)) {
            return false;
        }
        $nome = $m[1];
        $aggiunti = u6_host_aggiunti();
        return in_array($nome, ['localhost', '127.0.0.1', '[::1]'], true) || in_array('*', $aggiunti, true)
            || in_array($nome, $aggiunti, true);
    }

    /** Il controllo vale qui? Sempre con php -S; con un altro server solo se U6_HOST c'e'. */
    function u6_host_controllato(): bool
    {
        return PHP_SAPI === 'cli-server' || u6_host_aggiunti() !== [];
    }

    /** 421 e fine se l'Host non e' ammesso (vedi in testa). */
    function u6_controlla_host(): void
    {
        if (u6_host_controllato() && !u6_host_ammesso()) {
            http_response_code(421);
            header('Content-Type: text/plain; charset=utf-8');
            header('Cache-Control: no-store');
            echo "Nome del server non ammesso (Host). Aprite il sito da http://127.0.0.1 o http://localhost, "
                . "o aggiungete il nome con la variabile U6_HOST (mappa/servi.sh).\n";
            exit;
        }
    }

    /** Le intestazioni di sicurezza, con la CSP data (U6_CSP_PAGINE o U6_CSP_API). */
    function u6_intestazioni(string $csp = U6_CSP_PAGINE, string $referrer = 'same-origin'): void
    {
        if (headers_sent()) {
            return;
        }
        header_remove('X-Powered-By');
        header('Content-Security-Policy: ' . $csp);
        header('X-Content-Type-Options: nosniff');
        header('Referrer-Policy: ' . $referrer);
    }
}
