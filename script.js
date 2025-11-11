$(document).ready(function() {
    // DOM Elements
    const $fileInput = $('#image-upload');
    const $fileInfo = $('#file-info');
    const $originalImg = $('#original-img');
    const $cartoonImg = $('#cartoon-img');
    const $processBtn = $('#process-btn');
    const $downloadBtn = $('#download-btn');
    const $dropZone = $('#drop-zone');

    // Update slider values
    $('.slider').on('input', function() {
        const $valueSpan = $(this).siblings('.slider-value');
        $valueSpan.text($(this).val());
    });

    // Handle file selection
    $fileInput.on('change', function() {
        const file = this.files[0];
        if (file) {
            // Update file info
            $fileInfo.text(`${file.name} (${(file.size / 1024).toFixed(1)} KB)`);
            
            // Preview image
            const reader = new FileReader();
            reader.onload = function(e) {
                $originalImg.attr('src', e.target.result);
                $cartoonImg.attr('src', '/static/images/placeholder.jpg');
                $processBtn.prop('disabled', false);
            };
            reader.readAsDataURL(file);
            
            // Add active class to drop zone
            $dropZone.addClass('active');
            setTimeout(() => $dropZone.removeClass('active'), 2000);
        }
    });

    // Drag and drop functionality
    $dropZone.on('dragover', function(e) {
        e.preventDefault();
        $(this).addClass('dragover');
    });

    $dropZone.on('dragleave', function() {
        $(this).removeClass('dragover');
    });

    $dropZone.on('drop', function(e) {
        e.preventDefault();
        $(this).removeClass('dragover');
        
        const files = e.originalEvent.dataTransfer.files;
        if (files.length > 0) {
            $fileInput[0].files = files;
            $fileInput.trigger('change');
        }
    });

    // Process image
    $processBtn.on('click', function() {
        const file = $fileInput[0].files[0];
        if (!file) return;

        // Show loading state
        $('#btn-text').text('Processing...');
        $('#btn-spinner').addClass('active');
        $processBtn.prop('disabled', true);

        const formData = new FormData();
        formData.append('file', file);
        formData.append('edge', $('#edge-range').val());
        formData.append('color', $('#color-range').val());
        formData.append('blur', $('#blur-range').val());

        $.ajax({
            url: '/upload',
            type: 'POST',
            data: formData,
            processData: false,
            contentType: false,
            success: function(data) {
                // Display results
                $cartoonImg.attr('src', data.cartoon + '?' + new Date().getTime());
                
                // Enable download
                $downloadBtn.attr('href', data.cartoon);
                $downloadBtn.attr('download', `cartoon_${data.filename}`);
            },
            error: function(xhr) {
                alert('Error: ' + (xhr.responseJSON?.error || 'Failed to process image'));
            },
            complete: function() {
                $('#btn-text').text('Cartoonify Again');
                $('#btn-spinner').removeClass('active');
                $processBtn.prop('disabled', false);
            }
        });
    });
});