document.addEventListener('DOMContentLoaded', () => {
    const convertBtn = document.getElementById('convert-btn');
    const copyBtn = document.getElementById('copy-btn');
    const originalText = document.getElementById('original-text');
    const convertedText = document.getElementById('converted-text');
    const recipient = document.getElementById('recipient');

    convertBtn.addEventListener('click', async () => {
        const text = originalText.value.trim();
        const target = recipient.value;

        if (!text) {
            alert('변환할 내용을 입력하세요.');
            originalText.focus();
            return;
        }

        convertedText.value = 'AI가 메시지를 생성하고 있습니다. 잠시만 기다려 주세요...';
        convertBtn.disabled = true;
        convertBtn.textContent = '변환 중...';

        try {
            // 로컬 테스트 시 URL을 http://127.0.0.1:5001/{project-id}/{location}/convert 와 같이 수정해야 합니다.
            // Firebase 배포 후에는 '/convert' 경로를 사용합니다.
            const response = await fetch('/convert', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    text: text,
                    recipient: target,
                }),
            });

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.error || '알 수 없는 오류가 발생했습니다.');
            }

            const data = await response.json();
            convertedText.value = data.converted_text;

        } catch (error) {
            console.error('Error:', error);
            convertedText.value = `오류가 발생했습니다: ${error.message}`;
        } finally {
            convertBtn.disabled = false;
            convertBtn.textContent = '변환하기';
        }
    });

    copyBtn.addEventListener('click', () => {
        if (!convertedText.value || convertedText.value.startsWith('AI가 메시지를') || convertedText.value.startsWith('오류가')) {
            alert('복사할 내용이 없습니다.');
            return;
        }
        
        navigator.clipboard.writeText(convertedText.value)
            .then(() => {
                copyBtn.textContent = '복사 완료!';
                setTimeout(() => {
                    copyBtn.textContent = '복사하기';
                }, 2000);
            })
            .catch(err => {
                console.error('복사 실패:', err);
                alert('클립보드 복사에 실패했습니다.');
            });
    });
});
